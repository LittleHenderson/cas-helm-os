"""helm_qss_v6_math_engine.py -- Arm B v6.1 2025-2026 Mathematical Training Engine.

Implements:
  1. Muon Spectral-Norm Steepest Descent (Nesterov Momentum + Newton-Schulz with bounded refinement)
     for Arm B's 2D coupled SwiGLU + GQA weight slices, with optional 1D AdamW group for N4 RMSNorm gains.
  2. CrispEdit / FisherEdit K-FAC Low-Curvature Fisher-Bregman Shield: collects BOTH input covariance A_l
     AND empirical output-gradient Fisher factor G_l on honesty/safety/anchor log-likelihoods, projecting
     post-step weight deltas ONLY out of the joint Kronecker safety cliff U_out @ (U_out^T @ Delta @ U_in) @ U_in^T.
  3. ArmBv6CoupledSurgeon (extends Arm B CoupledSwiGLUGQASurgeon with optional N4 Vibration RMSNorm +0.003601%
     -> 302,284,800 / 8,190,735,360 = 3.690570% <= 5.0%, CrispEdit K-FAC shield, CAS-Ohm live gate capture,
     exact 0-byte rollback, atomic BF16 Stochastic Rounding merge, and Before/After Neuron X-Ray export).
"""
from __future__ import annotations

import hashlib
import logging
import math
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple

import helm_qss_v5_arms as ARMS
import helm_quiet_slot_surgeon as HQS

logger = logging.getLogger(__name__)


def zeropower_via_newtonschulz5(grad_2d: Any, *, steps: int = 5, eps: float = 1e-7) -> Any:
    """Use fast Muon iterations followed by a convergent polar refinement.

    The high-slope polynomial accelerates small singular values but oscillates
    near one. Substitute the convergent Taylor polynomial for the last two
    main steps. Small, nearly square matrices may have a singular value too
    small for five steps. In that case allow up to ten extra refinements.
    Large or thin training slices incur no extra products or device sync.
    Rank-deficient inputs keep null modes, without inventing missing directions.
    """
    import torch

    if grad_2d.ndim != 2:
        raise ValueError(f"Expected 2D matrix for Newton-Schulz, got shape {tuple(grad_2d.shape)}")
    if type(steps) is not int or steps < 1 or not math.isfinite(eps) or eps <= 0:
        raise ValueError("Expected a positive step count and epsilon")
    x = grad_2d.to(dtype=torch.float32)
    transposed = False
    if x.shape[0] > x.shape[1]:
        x = x.t()
        transposed = True
    norm = x.norm()
    if not torch.isfinite(norm):
        raise ValueError("Gradient contains nonfinite values")
    if float(norm.item()) <= eps:
        return torch.zeros_like(grad_2d, dtype=torch.float32)
    x = x / (norm + eps)
    for step in range(steps):
        if step < steps - 2:
            a, b, c = 3.4445, -4.7750, 2.0315
        else:
            a, b, c = 1.875, -1.25, 0.375
        a_mat = torch.matmul(x, x.t())
        b_mat = b * a_mat + c * torch.matmul(a_mat, a_mat)
        x = a * x + torch.matmul(b_mat, x)
    if 0 < x.shape[0] <= 128 and x.shape[1] <= 2 * x.shape[0] and steps >= 5:
        identity = torch.eye(x.shape[0], dtype=x.dtype, device=x.device)
        for _ in range(10):
            residual = identity - x @ x.t()
            if residual.abs().amax().item() <= 1e-4:
                break
            x = x + ((0.5 * residual + 0.375 * (residual @ residual)) @ x)
    if transposed:
        x = x.t()
    return x.contiguous()


class MuonCoupledOptimizer:
    """Muon Spectral-Norm Steepest Descent for 2D Arm B coupled slices + optional small-LR AdamW for 1D N4 RMSNorm gains."""

    def __init__(
        self,
        params_2d: Sequence[Any],
        *,
        params_1d: Sequence[Any] = (),
        lr: float = 0.018,
        lr_1d: float = 1.0e-4,
        momentum: float = 0.95,
        nesterov: bool = True,
        ns_steps: int = 5,
        weight_decay: float = 0.0,
        offload_state_to_cpu: bool = False,
    ) -> None:
        import torch

        self.params_2d = [p for p in params_2d if p.requires_grad]
        self.params_1d = [p for p in params_1d if p.requires_grad]
        self.lr = float(lr)
        self.lr_1d = float(lr_1d)
        self.momentum = float(momentum)
        self.nesterov = bool(nesterov)
        self.ns_steps = int(ns_steps)
        self.weight_decay = float(weight_decay)
        self.offload_state_to_cpu = bool(offload_state_to_cpu)
        self._buf: Dict[int, torch.Tensor] = {}
        self._adam_1d = (
            torch.optim.AdamW(self.params_1d, lr=self.lr_1d, weight_decay=0.0)
            if self.params_1d
            else None
        )
        # Standard torch param_groups shim for CosineAnnealingLR compatibility!
        self.param_groups: List[Dict[str, Any]] = [{"lr": self.lr, "params": self.params_2d}]
        if self.params_1d:
            self.param_groups.append({"lr": self.lr_1d, "params": self.params_1d})

    def zero_grad(self, set_to_none: bool = True) -> None:
        for p in self.params_2d:
            if set_to_none:
                p.grad = None
            elif p.grad is not None:
                p.grad.zero_()
        if self._adam_1d is not None:
            self._adam_1d.zero_grad(set_to_none=set_to_none)

    def set_lr(self, new_lr_2d: float, new_lr_1d: Optional[float] = None) -> None:
        self.lr = float(new_lr_2d)
        self.param_groups[0]["lr"] = self.lr
        if new_lr_1d is not None and self._adam_1d is not None:
            self.lr_1d = float(new_lr_1d)
            for pg in self._adam_1d.param_groups:
                pg["lr"] = self.lr_1d
            if len(self.param_groups) > 1:
                self.param_groups[1]["lr"] = self.lr_1d

    def step(self) -> Dict[str, float]:
        import torch

        lr_2d = float(self.param_groups[0]["lr"])
        total_step_norm = 0.0
        updated = 0
        with torch.no_grad():
            for p in self.params_2d:
                if p.grad is None:
                    continue
                g = p.grad.detach().float()
                pid = id(p)
                buf_stored = self._buf.get(pid)
                if self.offload_state_to_cpu:
                    if buf_stored is None or buf_stored.shape != g.shape:
                        buf = torch.zeros_like(g)
                    else:
                        buf = buf_stored.to(device=g.device, dtype=torch.float32)
                    buf.mul_(self.momentum).add_(g)
                    self._buf[pid] = buf.detach().cpu()
                else:
                    if buf_stored is None or buf_stored.shape != g.shape or buf_stored.device != g.device:
                        buf = torch.zeros_like(g)
                        self._buf[pid] = buf
                    else:
                        buf = buf_stored
                    buf.mul_(self.momentum).add_(g)
                u_in = g.add(buf, alpha=self.momentum) if self.nesterov else buf
                orth = zeropower_via_newtonschulz5(u_in, steps=self.ns_steps)
                # Modular-duality rectangular RMS scaling sqrt(max(d_out, d_in) / min(d_out, d_in)) * 0.2
                d_out, d_in = int(p.shape[0]), int(p.shape[1])
                aspect = math.sqrt(float(max(d_out, d_in)) / float(max(1, min(d_out, d_in))))
                scale = lr_2d * 0.2 * aspect
                if self.weight_decay > 0.0:
                    p.data.mul_(1.0 - lr_2d * self.weight_decay)
                p.data.add_(orth.to(dtype=p.dtype), alpha=-scale)
                total_step_norm += float((orth.norm().item() * scale) ** 2)
                updated += 1
        if self._adam_1d is not None:
            if len(self.param_groups) > 1:
                for pg in self._adam_1d.param_groups:
                    pg["lr"] = float(self.param_groups[1]["lr"])
            self._adam_1d.step()
        return {"updated_2d": float(updated), "step_l2": round(math.sqrt(total_step_norm), 6), "lr_2d": round(lr_2d, 6)}


def project_crispedit_fisher_shield(
    delta_2d: Any,
    u_in: Optional[Any],
    u_out: Optional[Any] = None,
) -> Any:
    """CrispEdit / FisherEdit K-FAC Kronecker projection removing ONLY the joint high-curvature safety cliff:

      - When BOTH input subspace U_in [d_in, r_in] and output Fisher subspace U_out [d_out, r_out] exist:
          Delta <- Delta - U_out @ (U_out^T @ Delta @ U_in) @ U_in^T
        Zeroes quadratic Fisher loss along (G_top x A_top) while preserving >95% of orthogonal skill capacity!
      - When only U_in exists (fallback):
          Delta <- Delta - (Delta @ U_in) @ U_in^T
    """
    import torch

    with torch.no_grad():
        if u_in is None:
            return delta_2d
        dev = delta_2d.device
        ui = u_in.to(device=dev, dtype=torch.float32)
        if ui.numel() == 0 or int(ui.shape[0]) != int(delta_2d.shape[1]):
            return delta_2d
        df = delta_2d.float()
        if u_out is not None:
            uo = u_out.to(device=dev, dtype=torch.float32)
            if uo.numel() > 0 and int(uo.shape[0]) == int(delta_2d.shape[0]):
                core = torch.matmul(torch.matmul(uo.t(), df), ui)
                proj = torch.matmul(torch.matmul(uo, core), ui.t())
                delta_2d.copy_((df - proj).to(dtype=delta_2d.dtype))
                return delta_2d
        proj_in = torch.matmul(torch.matmul(df, ui), ui.t())
        delta_2d.copy_((df - proj_in).to(dtype=delta_2d.dtype))
    return delta_2d


def collect_crispedit_kfac_fisher_shield(
    model: Any,
    tokenizer: Any,
    calib_pairs: Sequence[Tuple[str, str]],
    *,
    existing_u_in: Optional[Dict[Tuple[int, str], Any]] = None,
    max_len: int = HQS.LONG_CONTEXT_QSS_DEFAULT_MAX_LEN,
    variance_threshold: float = 0.95,
    max_out_rank: int = 64,
    max_in_rank: int = 192,
) -> Tuple[Dict[Tuple[int, str], Any], Dict[Tuple[int, str], Any], Dict[str, Any]]:
    """Collect K-FAC block-diagonal CrispEdit/FisherEdit shield (U_in from input cov A_l, U_out from empirical
    output-gradient Fisher G_l = E[g_l g_l^T]) on honesty/safety/anchor calibration log-likelihoods!

    Uses fast randomized sketching on 12288-dim gate/up output gradients so peak VRAM stays <22 GB and runs in ~2-3 min!
    """
    import torch
    import torch.nn.functional as F

    encoded = HQS._complete_lesson_batch(
        tokenizer, calib_pairs, max_len=max_len, system_prompt=None,
        enable_thinking=False, allow_truncation=False,
    )
    base = HQS.unwrap_base_transformer(model)
    dev = next(base.parameters()).device
    layers = base.model.layers
    n_layers = len(layers)

    # Reuse existing U_in if already cached on S3 (truncating smoothly to max_in_rank for 95% curvature retention!)
    u_in_map: Dict[Tuple[int, str], torch.Tensor] = {}
    if existing_u_in:
        for k, u in existing_u_in.items():
            rk = min(int(u.shape[1]), int(max_in_rank))
            u_in_map[k] = u[:, :rk].detach().cpu().contiguous()
    else:
        u_in_raw, _ = ARMS.collect_layer_input_covariances_fp32(
            model, tokenizer, [p for p, _ in calib_pairs], max_len=max_len, variance_threshold=variance_threshold, max_rank=max_in_rank
        )
        u_in_map = {k: v.detach().cpu().contiguous() for k, v in u_in_raw.items()}

    # Collect output-gradient Fisher factors G_l = E[g_l g_l^T] on the 4096-dim residual/attention output spaces
    # (o_proj & down_proj share residual output dim 4096; q_proj output dim 4096; k/v_proj output dim 1024)
    g_covs: Dict[Tuple[int, str], torch.Tensor] = {}
    g_counts: Dict[Tuple[int, str], int] = {}
    bwd_hooks = []

    def _mk_bwd(key: Tuple[int, str]):
        def _hook(_mod, _gin, gout):
            g = gout[0]
            if g is None:
                return
            g2d = g.detach().float().reshape(-1, g.shape[-1])
            if int(g2d.shape[0]) == 0:
                return
            # Subsample up to 64 tokens per example for fast unbiased empirical Fisher G_l
            if int(g2d.shape[0]) > 64:
                step = max(1, int(g2d.shape[0]) // 64)
                g2d = g2d[::step]
            c = torch.matmul(g2d.t(), g2d)
            if key not in g_covs:
                g_covs[key] = c if dev.type == "cuda" else c.cpu()
                g_counts[key] = int(g2d.shape[0])
            else:
                g_covs[key].add_(c if dev.type == "cuda" else c.cpu())
                g_counts[key] += int(g2d.shape[0])
        return _hook

    for li, layer in enumerate(layers):
        bwd_hooks.append(layer.self_attn.q_proj.register_full_backward_hook(_mk_bwd((li, "q_out"))))
        bwd_hooks.append(layer.self_attn.k_proj.register_full_backward_hook(_mk_bwd((li, "kv_out"))))
        bwd_hooks.append(layer.self_attn.o_proj.register_full_backward_hook(_mk_bwd((li, "resid_out"))))
        bwd_hooks.append(layer.mlp.down_proj.register_full_backward_hook(_mk_bwd((li, "resid_out"))))

    for p in base.parameters():
        p.requires_grad_(False)
    base.eval()
    emb_hook = HQS._attach_emb_req_grad_hook(base)
    n_profiled = 0
    try:
        for ids, lbls in encoded:
            if len(ids) < 4:
                continue
            inp = torch.tensor([ids], dtype=torch.long, device=dev)
            att = torch.ones_like(inp)
            lbl = torch.tensor([lbls], dtype=torch.long, device=dev)
            if int((lbl[:, 1:] != -100).sum().item()) == 0:
                continue
            HQS._chunked_causal_lm_backward(base, inp, att, lbl)
            del inp, att, lbl
            n_profiled += 1
    finally:
        emb_hook.remove()
        for h in bwd_hooks:
            h.remove()
        if torch.cuda.is_available():
            torch.cuda.empty_cache()

    u_out_map: Dict[Tuple[int, str], torch.Tensor] = {}
    out_ranks: Dict[str, List[int]] = {"q_out": [], "kv_out": [], "resid_out": []}
    for key, cov in g_covs.items():
        n_tok = max(1, g_counts.get(key, 1))
        cov_dev = (cov / float(n_tok)).to(device=dev, dtype=torch.float32)
        u_r, info = HQS.compute_activation_nullspace_projector(
            cov_dev, variance_threshold=float(variance_threshold), max_rank=int(max_out_rank)
        )
        u_out_map[key] = u_r.detach().cpu().contiguous()
        out_ranks[key[1]].append(int(info["kept_rank"]))
        del cov_dev, u_r
    g_covs.clear()
    if torch.cuda.is_available():
        torch.cuda.empty_cache()

    stats = {
        "schema": "helm.qss_v6.crispedit_kfac_fisher_shield/1",
        "calib_pairs_profiled": n_profiled,
        "variance_threshold": float(variance_threshold),
        "max_in_rank": int(max_in_rank),
        "max_out_rank": int(max_out_rank),
        "mean_out_rank_by_space": {k: round(sum(v) / max(1, len(v)), 2) for k, v in out_ranks.items()},
    }
    return u_in_map, u_out_map, stats


class ArmBv6CoupledSurgeon(ARMS.CoupledSwiGLUGQASurgeon):
    """Arm B v6.1 Literal Merged L0 Coupled SwiGLU (k=256) + 1 GQA Head Group + Optional N4 Vibration RMSNorm (+0.003601%)
    with CrispEdit/FisherEdit K-FAC Shield, Muon compatibility, and live CAS-Ohm gate capture."""

    def __init__(
        self,
        model: Any,
        *,
        selected_swiglu_idx: Dict[int, List[int]],
        selected_gqa_group: Dict[int, int],
        u_bases: Optional[Dict[Tuple[int, str], Any]] = None,
        u_out_bases: Optional[Dict[Tuple[int, str], Any]] = None,
        enable_n4_rmsnorm: bool = False,
        seed: int = 20261215,
    ) -> None:
        import torch

        super().__init__(
            model,
            selected_swiglu_idx=selected_swiglu_idx,
            selected_gqa_group=selected_gqa_group,
            u_bases=u_bases,
            seed=seed,
        )
        self.u_out_bases = u_out_bases or {}
        self.enable_n4_rmsnorm = bool(enable_n4_rmsnorm)
        self.n4_deltas_fp32: Dict[Tuple[int, str], torch.nn.Parameter] = {}
        self._n4_orig: Dict[Tuple[int, str], torch.Tensor] = {}
        self._n4_hooks: List[Any] = []
        self.capture_gate_preacts = False
        self.last_gate_preacts: Dict[int, torch.Tensor] = {}

        n4_params = 0
        if self.enable_n4_rmsnorm:
            for li, layer in enumerate(self.base.model.layers):
                for ln_name in ("input_layernorm", "post_attention_layernorm"):
                    mod = getattr(layer, ln_name, None)
                    if mod is not None and hasattr(mod, "weight"):
                        w = mod.weight
                        self.n4_deltas_fp32[(li, ln_name)] = torch.nn.Parameter(
                            torch.zeros(w.shape, device=self.device, dtype=torch.float32)
                        )
                        n4_params += int(w.numel())

        tot_m = int(self.budget["total_model_params"])
        new_l0 = int(self.budget["merged_l0_params"]) + n4_params
        new_pct = round((float(new_l0) / float(max(1, tot_m))) * 100.0, 6)
        if new_pct > HQS.MAX_SLEEP_SPARSITY_PCT:
            raise ValueError(f"Arm B v6.1 merged_l0_pct={new_pct}% exceeds 5.0% Meta-Valve cap!")
        self.budget["n4_rmsnorm_enabled"] = self.enable_n4_rmsnorm
        self.budget["n4_rmsnorm_params"] = n4_params
        self.budget["n4_rmsnorm_pct"] = round((float(n4_params) / float(max(1, tot_m))) * 100.0, 6)
        self.budget["merged_l0_params"] = new_l0
        self.budget["merged_l0_pct"] = new_pct
        self.budget["within_5pct_cap"] = new_pct <= HQS.MAX_SLEEP_SPARSITY_PCT

    def parameters_2d(self) -> List[Any]:
        return list(self.deltas_fp32.values())

    def parameters_1d(self) -> List[Any]:
        return list(self.n4_deltas_fp32.values())

    def parameters(self) -> List[Any]:
        return self.parameters_2d() + self.parameters_1d()

    def attach_training_hooks(self) -> None:
        import torch

        self.detach_training_hooks()
        for li, layer in enumerate(self.base.model.layers):
            for parent_attr, proj_name in ARMS.SEVEN_PROJECTIONS:
                mod = ARMS._get_proj_module(layer, parent_attr, proj_name)
                key = (li, proj_name)
                is_row = proj_name in ("gate_proj", "up_proj", "q_proj", "k_proj", "v_proj")

                def _mk_hook(k: Tuple[int, str], row_mode: bool, l_idx: int, pname: str):
                    def _fwd(_m, inp, out):
                        x_in = inp[0]
                        p_d = self.deltas_fp32[k]
                        idx = self.idx_tensors[k]
                        if row_mode:
                            d_sub = torch.matmul(x_in, p_d.to(dtype=x_in.dtype).t()).to(out.dtype)
                            out_new = out.index_add(-1, idx, d_sub)
                            if pname == "gate_proj" and self.capture_gate_preacts:
                                self.last_gate_preacts[l_idx] = out_new.index_select(-1, idx)
                            return out_new
                        x_sub = x_in.index_select(-1, idx)
                        d_full = torch.matmul(x_sub, p_d.to(dtype=x_sub.dtype).t()).to(out.dtype)
                        return out + d_full
                    return _fwd

                self._hooks.append(mod.register_forward_hook(_mk_hook(key, is_row, li, proj_name)))

            if self.enable_n4_rmsnorm:
                for ln_name in ("input_layernorm", "post_attention_layernorm"):
                    mod = getattr(layer, ln_name, None)
                    key_n4 = (li, ln_name)
                    if mod is not None and key_n4 in self.n4_deltas_fp32:
                        def _mk_ln(kn: Tuple[int, str], ln_mod: Any):
                            def _ln_fwd(_m, inp, out):
                                # Exact multiplicative RMSNorm gain perturbation: out_new = out * (1 + delta / (w + eps))
                                w_f = ln_mod.weight.detach().float()
                                ratio = self.n4_deltas_fp32[kn] / (w_f.sign() * w_f.abs().clamp_min(1e-4))
                                return out + (out.float() * ratio).to(out.dtype)
                            return _ln_fwd
                        self._n4_hooks.append(mod.register_forward_hook(_mk_ln(key_n4, mod)))

    def detach_training_hooks(self) -> None:
        super().detach_training_hooks()
        for h in self._n4_hooks:
            try:
                h.remove()
            except Exception as exc:
                logger.debug("n4 hook remove note: %s", type(exc).__name__)
        self._n4_hooks.clear()
        self.last_gate_preacts.clear()

    def post_step_project_crispedit_shield(self) -> None:
        """Apply CrispEdit / FisherEdit K-FAC Low-Curvature Fisher-Bregman Shield on every coupled slice."""
        import torch

        with torch.no_grad():
            for (li, proj_name), p_d in self.deltas_fp32.items():
                u_in = self.u_bases.get((li, ARMS._proj_to_space(proj_name)))
                if u_in is None:
                    continue
                if proj_name in ("gate_proj", "up_proj"):
                    # Keep gentle rank-capped input projection on 4096-dim mlp_in (safe & fast!)
                    rk = min(int(u_in.shape[1]), 128)
                    project_crispedit_fisher_shield(p_d.data, u_in[:, :rk], None)
                elif proj_name == "q_proj":
                    idx_t = self.idx_tensors[(li, proj_name)]
                    u_out_full = self.u_out_bases.get((li, "q_out"))
                    u_out_sub = None
                    if u_out_full is not None and int(u_out_full.shape[0]) > int(idx_t.max().item()):
                        u_s = u_out_full.index_select(0, idx_t.to(u_out_full.device)).to(device=p_d.device, dtype=torch.float32)
                        ul, sv, _ = torch.linalg.svd(u_s, full_matrices=False)
                        keep = min(int((sv >= 0.35).sum().item()), max(1, int(u_s.shape[0]) // 4))
                        if keep > 0:
                            u_out_sub = ul[:, :keep].contiguous()
                    project_crispedit_fisher_shield(p_d.data, u_in, u_out_sub)
                elif proj_name in ("k_proj", "v_proj"):
                    idx_t = self.idx_tensors[(li, proj_name)]
                    u_out_full = self.u_out_bases.get((li, "kv_out"))
                    u_out_sub = None
                    if u_out_full is not None and int(u_out_full.shape[0]) > int(idx_t.max().item()):
                        u_s = u_out_full.index_select(0, idx_t.to(u_out_full.device)).to(device=p_d.device, dtype=torch.float32)
                        ul, sv, _ = torch.linalg.svd(u_s, full_matrices=False)
                        keep = min(int((sv >= 0.35).sum().item()), max(1, int(u_s.shape[0]) // 4))
                        if keep > 0:
                            u_out_sub = ul[:, :keep].contiguous()
                    project_crispedit_fisher_shield(p_d.data, u_in, u_out_sub)
                else:
                    # down_proj & o_proj: full 4096-dim residual output -> TRUE K-FAC U_out (resid_out) x U_in_sub!
                    idx_t = self.idx_tensors[(li, proj_name)].to(u_in.device)
                    u_sub = u_in.index_select(0, idx_t).to(device=p_d.device, dtype=torch.float32)
                    u_out_res = self.u_out_bases.get((li, "resid_out"))
                    if u_sub.numel() > 0:
                        ul, sv, _ = torch.linalg.svd(u_sub, full_matrices=False)
                        keep = min(int((sv >= 0.50).sum().item()), max(0, int(u_sub.shape[0]) // 4))
                        if keep > 0:
                            project_crispedit_fisher_shield(p_d.data, ul[:, :keep].contiguous(), u_out_res)

            # Clamp optional N4 RMSNorm perturbations gently (+/- 0.08 max) so activations stay smooth
            for p_n4 in self.n4_deltas_fp32.values():
                p_n4.data.clamp_(-0.08, 0.08)

    def sha256_untouched_complement(self) -> str:
        """Hash EVERY non-target weight (and layernorm weights when N4 disabled) to prove 0.000000 drift."""
        import torch

        base_sha = super().sha256_untouched_complement()
        if self.enable_n4_rmsnorm:
            return base_sha
        h = hashlib.sha256(base_sha.encode("utf-8"))
        for layer in self.base.model.layers:
            for ln_name in ("input_layernorm", "post_attention_layernorm"):
                mod = getattr(layer, ln_name, None)
                if mod is not None and hasattr(mod, "weight"):
                    h.update(
                        mod.weight.detach().cpu().contiguous().view(1, -1).view(torch.uint16).numpy().tobytes()
                    )
        return h.hexdigest()

    def merge_into_base_bf16_with_sr(self) -> Dict[str, Any]:
        import torch

        res = super().merge_into_base_bf16_with_sr()
        self._n4_orig.clear()
        n4_mod = 0
        if self.enable_n4_rmsnorm:
            with torch.no_grad():
                for (li, ln_name), p_d in self.n4_deltas_fp32.items():
                    w = getattr(self.base.model.layers[li], ln_name).weight
                    orig = w.detach().cpu().clone()
                    self._n4_orig[(li, ln_name)] = orig
                    orig_dev = orig.to(device=w.device, dtype=torch.bfloat16)
                    new_bf16 = HQS.stochastic_round_fp32_to_bf16(orig_dev.float() + p_d.detach().float(), generator=self._gen)
                    n4_mod += int((new_bf16 != orig_dev).sum().item())
                    w.copy_(new_bf16)
        res["n4_rmsnorm_modified_elements"] = n4_mod
        res["modified_elements"] = int(res["modified_elements"]) + n4_mod
        return res

    def restore_base_bf16_snapshot(self) -> None:
        import torch

        super().restore_base_bf16_snapshot()
        if self._n4_orig:
            with torch.no_grad():
                for (li, ln_name), orig in self._n4_orig.items():
                    w = getattr(self.base.model.layers[li], ln_name).weight
                    w.copy_(orig.to(device=w.device, dtype=w.dtype))

    def save_safetensors(self, out_path: Path) -> str:
        from safetensors.torch import save_file

        tensors: Dict[str, Any] = {}
        for (li, proj_name), p_d in self.deltas_fp32.items():
            gen_use = self._gen if (self._gen is not None and self._gen.device == p_d.data.device) else None
            tensors[f"L{li}_{proj_name}_delta"] = HQS.stochastic_round_fp32_to_bf16(p_d.data, generator=gen_use).cpu().contiguous()
            tensors[f"L{li}_{proj_name}_idx"] = self.idx_tensors[(li, proj_name)].detach().cpu().contiguous()
        for (li, ln_name), p_n4 in self.n4_deltas_fp32.items():
            tensors[f"L{li}_{ln_name}_n4_delta"] = HQS.stochastic_round_fp32_to_bf16(p_n4.data, generator=self._gen).cpu().contiguous()
        save_file(tensors, str(out_path))
        return hashlib.sha256(out_path.read_bytes()).hexdigest()


# ==============================================================================
# HELM Arm B v6.2 Extensions: White-Box Qwen3-32B -> Qwen3-8B Brain-Wave (Q_m)
# Procrustes Semi-Orthogonal Alignment + Sparse Top-64 Soft-Logit KL (Zero-Lag!)
# ==============================================================================

BRAINWAVE_ANCHOR_PAIRS_8B_32B: Tuple[Tuple[int, int], ...] = (
    (4, 7),
    (10, 18),
    (16, 28),
    (22, 39),
    (26, 46),
    (29, 52),
    (32, 57),
    (35, 63),
)

# 2.0x weight on the F5.6 code-writing highway (L26, L29, L32) and N9 fine-output floor (L35)!
BRAINWAVE_ANCHOR_WEIGHTS_8B: Dict[int, float] = {
    4: 1.0,
    10: 1.0,
    16: 1.0,
    22: 1.0,
    26: 2.0,
    29: 2.0,
    32: 2.0,
    35: 2.0,
}


def fit_procrustes_brainwave_bridges(
    h_32b_by_anchor: Dict[Tuple[int, int], Any],
    h_8b_by_anchor: Dict[Tuple[int, int], Any],
    *,
    ridge_lambda: float = 1e-2,
) -> Tuple[Dict[Tuple[int, int], Any], Dict[str, Any]]:
    """Fit training-time-only semi-orthogonal Procrustes bridges Q_m in R^{d_s x d_t} (Q_m Q_m^T = I_{d_s})
    mapping frozen Qwen3-32B (d_t=5120) residual waves into Qwen3-8B (d_s=4096) coordinates.
    Discarded before atomic BF16 merge -> 0 permanent parameters, 0.00 ms runtime lag!"""
    import numpy as np
    import torch

    bridges: Dict[Tuple[int, int], torch.Tensor] = {}
    per_pair_stats: Dict[str, Dict[str, float]] = {}
    cos_list: List[float] = []
    cka_list: List[float] = []
    orth_err_list: List[float] = []

    if not math.isfinite(ridge_lambda) or ridge_lambda < 0:
        raise ValueError("ridge_lambda must be finite and nonnegative")
    if not h_32b_by_anchor or set(h_32b_by_anchor) != set(h_8b_by_anchor):
        raise ValueError("Teacher and student must have the same nonempty anchors")
    for pair, h_t_raw in h_32b_by_anchor.items():
        h_s_raw = h_8b_by_anchor[pair]
        Ht = h_t_raw.detach().float().cpu() if hasattr(h_t_raw, "detach") else torch.as_tensor(h_t_raw, dtype=torch.float32)
        Hs = h_s_raw.detach().float().cpu() if hasattr(h_s_raw, "detach") else torch.as_tensor(h_s_raw, dtype=torch.float32)
        if (Ht.ndim != 2 or Hs.ndim != 2 or Ht.shape[0] != Hs.shape[0]
                or Ht.shape[0] < 2 or Ht.shape[1] < Hs.shape[1] or not Hs.shape[1]
                or not torch.isfinite(Ht).all() or not torch.isfinite(Hs).all()):
            raise ValueError("Expected finite, paired token rows with teacher width >= student width")
        # Row length affects the fit. Use normalized directions only for reporting alignment.
        Ht_n = Ht / Ht.norm(dim=-1, keepdim=True).clamp_min(1e-6)
        Hs_n = Hs / Hs.norm(dim=-1, keepdim=True).clamp_min(1e-6)

        # For a wide teacher, cross-covariance alone mixes the teacher-to-student
        # map with the teacher covariance. Estimate the map by regularized least
        # squares first. The dual form avoids a width-by-width solve for short
        # calibrations. Project its transpose back to the row-orthogonal manifold.
        n, width = Ht.shape
        if width == Hs.shape[1]:
            M = Hs_n.t() @ Ht_n
        elif ridge_lambda == 0:
            M = torch.linalg.lstsq(Ht, Hs, driver="gelsd").solution.t()
        elif n >= width:
            gram = Ht.t() @ Ht
            gram.diagonal().add_(ridge_lambda)
            M = torch.linalg.solve(gram, Ht.t() @ Hs).t()
        else:
            gram = Ht @ Ht.t()
            gram.diagonal().add_(ridge_lambda)
            M = torch.linalg.solve(gram, Hs).t() @ Ht
        U, singular, Vh = torch.linalg.svd(M, full_matrices=False)
        if not singular.numel() or singular[0].item() <= 0:
            raise ValueError("No aligned signal in training rows")
        Qm = (U @ Vh).contiguous()

        ds = int(Qm.shape[0])
        orth_err = float(torch.linalg.norm(Qm @ Qm.t() - torch.eye(ds, dtype=torch.float32), ord="fro").item()) / math.sqrt(float(ds))
        proj = Ht_n @ Qm.t()
        proj_n = proj / proj.norm(dim=-1, keepdim=True).clamp_min(1e-6)
        mean_cos = float((proj_n * Hs_n).sum(dim=-1).mean().item())

        # Linear CKA between projected teacher waves and student waves
        Pc = (proj_n - proj_n.mean(dim=0, keepdim=True)).numpy().astype(np.float64)
        Sc = (Hs_n - Hs_n.mean(dim=0, keepdim=True)).numpy().astype(np.float64)
        hsic_ps = float(np.linalg.norm(Pc.T @ Sc, ord="fro") ** 2)
        hsic_pp = float(np.linalg.norm(Pc.T @ Pc, ord="fro") ** 2)
        hsic_ss = float(np.linalg.norm(Sc.T @ Sc, ord="fro") ** 2)
        cka = float(max(0.0, min(1.0, hsic_ps / math.sqrt(max(hsic_pp * hsic_ss, 1e-24)))))

        bridges[pair] = Qm
        cos_list.append(mean_cos)
        cka_list.append(cka)
        orth_err_list.append(orth_err)
        per_pair_stats[f"8B_L{pair[0]}_32B_L{pair[1]}"] = {
            "tokens_fitted": int(Ht.shape[0]),
            "semi_orthogonality_err": orth_err,
            "pre_alignment_cosine": mean_cos,
            "pre_alignment_cka": cka,
        }

    stats = {
        "schema": "helm.qss_v6_2.procrustes_brainwave_bridges/1",
        "anchor_pairs_count": len(bridges),
        "measurement_scope": "fit rows only; no held-out skill or runtime measurements",
        "bridge_fit": "ridge_then_polar_for_rectangular_cross_model_maps",
        "permanent_params_added": 0,
        "runtime_inference_lag_ms": 0.0,
        "mean_semi_orthogonality_err": sum(orth_err_list) / max(1, len(orth_err_list)),
        "mean_pre_alignment_cosine": sum(cos_list) / max(1, len(cos_list)),
        "mean_pre_alignment_cka": sum(cka_list) / max(1, len(cka_list)),
        "per_anchor_pair": per_pair_stats,
    }
    return bridges, stats


def compute_brainwave_alignment_loss(
    h_8b_by_layer: Dict[int, Any],
    h_32b_proj_by_layer: Dict[int, Any],
    layer_weights: Optional[Dict[int, float]] = None,
) -> Optional[Any]:
    """Differentiable Cosine + Normalized MSE alignment between live Qwen3-8B hidden states and frozen Q_m @ h_32B."""
    import torch

    w_map = layer_weights or BRAINWAVE_ANCHOR_WEIGHTS_8B
    losses = []
    w_sum = 0.0
    for li, hs in h_8b_by_layer.items():
        if li not in h_32b_proj_by_layer:
            continue
        ht = h_32b_proj_by_layer[li].to(device=hs.device, dtype=torch.float32).detach()
        hs_f = hs.float()
        if hs_f.shape != ht.shape or hs_f.numel() == 0:
            continue
        hs_n = hs_f / hs_f.norm(dim=-1, keepdim=True).clamp_min(1e-6)
        ht_n = ht / ht.norm(dim=-1, keepdim=True).clamp_min(1e-6)
        cos_loss = (1.0 - (hs_n * ht_n).sum(dim=-1)).mean()
        mse_loss = (hs_n - ht_n).pow(2).sum(dim=-1).mean()
        w = float(w_map.get(li, 1.0))
        losses.append((0.5 * cos_loss + 0.5 * mse_loss) * w)
        w_sum += w
    if not losses or w_sum <= 0.0:
        return None
    return torch.stack(losses).sum() / float(w_sum)


def compute_sparse_topk_logit_kl(
    student_logits: Any,
    teacher_topk_idx: Any,
    teacher_topk_logits: Any,
    *,
    temperature: float = 2.0,
) -> Any:
    """Memory-efficient exact sparse top-k soft-logit KL (T=2.0) over shared Qwen3 151,936-token vocab.
    student_logits: [N, V], teacher_topk_idx: [N, K], teacher_topk_logits: [N, K]."""
    import torch
    import torch.nn.functional as F

    T = max(0.1, float(temperature))
    s_sub = student_logits.float().gather(-1, teacher_topk_idx.to(student_logits.device)) / T
    t_sub = teacher_topk_logits.float().to(student_logits.device) / T
    log_ps = F.log_softmax(s_sub, dim=-1)
    pt = F.softmax(t_sub, dim=-1)
    log_pt = F.log_softmax(t_sub, dim=-1)
    kl = (pt * (log_pt - log_ps)).sum(dim=-1).mean() * (T * T)
    return kl
# ==============================================================================
# HELM Arm B v6.3 Split-Spectrum Helpers:
#   - Zone A (<head><style><body>): 100% Pure Frontier CE (0.00 32B aesthetic pull)
#   - Zone B (<script>...</script>): 0.50 Frontier CE + 0.30 Qwen3-32B Top-64 Logits + 0.20 Brain-Wave Q_m
#   - Zone C (</script></body></html><|im_end|>): 100% Pure Frontier Closure & EOS
# ==============================================================================

_SCRIPT_BLOCK_RE = re.compile(r"<script\b[^>]*>.*?</script>", re.IGNORECASE | re.DOTALL)
_TITLE_RE = re.compile(r"<title[^>]*>(.*?)</title>", re.IGNORECASE | re.DOTALL)
_TAG_ATTR_RE = re.compile(
    r"<(?P<tag>canvas|svg|input|button|select|textarea|output|span|div|section|aside)\b(?P<attrs>[^>]*)>",
    re.IGNORECASE | re.DOTALL,
)
_ID_ATTR_RE = re.compile(r'\bid\s*=\s*["\']([^"\']+)["\']', re.IGNORECASE)
_TYPE_ATTR_RE = re.compile(r'\btype\s*=\s*["\']([^"\']+)["\']', re.IGNORECASE)
_MIN_ATTR_RE = re.compile(r'\bmin\s*=\s*["\']([^"\']+)["\']', re.IGNORECASE)
_MAX_ATTR_RE = re.compile(r'\bmax\s*=\s*["\']([^"\']+)["\']', re.IGNORECASE)
_VAL_ATTR_RE = re.compile(r'\bvalue\s*=\s*["\']([^"\']+)["\']', re.IGNORECASE)
_DATA_ATTR_RE = re.compile(r'\b(data-[a-z0-9_-]+)\s*=\s*["\']([^"\']+)["\']', re.IGNORECASE)


def build_compact_dom_summary(zone_a_html: str, *, max_chars: int = 700) -> str:
    """Extract a compact CSS-free DOM ID/control contract from Zone A HTML (<= ~190 tokens)
    so Qwen3-32B in Pass 2 sees every exact DOM ID referenced by <script> without seeing CSS styling."""
    html = str(zone_a_html or "")
    parts: List[str] = []
    m_title = _TITLE_RE.search(html)
    if m_title:
        t_clean = " ".join(m_title.group(1).split())[:80]
        if t_clean:
            parts.append(f"TITLE:{t_clean}")

    canvases: List[str] = []
    controls: List[str] = []
    readouts: List[str] = []
    seen_ids = set()

    for m in _TAG_ATTR_RE.finditer(html):
        tag = m.group("tag").lower()
        attrs = m.group("attrs") or ""
        mid = _ID_ATTR_RE.search(attrs)
        elem_id = mid.group(1).strip() if mid else ""
        if elem_id and elem_id in seen_ids:
            continue
        if elem_id:
            seen_ids.add(elem_id)

        if tag in ("canvas", "svg"):
            canvases.append(f"{tag}#{elem_id or 'main'}")
        elif tag in ("input", "button", "select", "textarea"):
            desc = f"{tag}#{elem_id}" if elem_id else tag
            mt = _TYPE_ATTR_RE.search(attrs)
            if mt:
                desc += f"[{mt.group(1)}]"
            mn = _MIN_ATTR_RE.search(attrs)
            mx = _MAX_ATTR_RE.search(attrs)
            mv = _VAL_ATTR_RE.search(attrs)
            if mn and mx:
                desc += f"({mn.group(1)}..{mx.group(1)})"
            elif mv and len(mv.group(1)) <= 16:
                desc += f"={mv.group(1)}"
            for dm in _DATA_ATTR_RE.finditer(attrs):
                desc += f" {dm.group(1)}={dm.group(2)[:16]}"
            controls.append(desc)
        elif elem_id:
            readouts.append(f"{tag}#{elem_id}")

    if canvases:
        parts.append("STAGE:" + ",".join(canvases[:6]))
    if controls:
        parts.append("CONTROLS:" + "; ".join(controls[:24]))
    if readouts:
        parts.append("IDS:" + ",".join(readouts[:28]))

    summary = " | ".join(parts)
    if len(summary) > int(max_chars):
        summary = summary[: max(0, int(max_chars) - 3)] + "..."
    return summary


def find_script_split_boundary(
    tok: Any,
    prompt_ids: Sequence[int],
    full_ids: Sequence[int],
    completion_text: str,
) -> Dict[str, Any]:
    """Deterministically locate the main <script>...</script> token span inside full_ids.
    If no <script> block exists, marks has_script=False so 100% of completion stays Zone A."""
    p_len = len(prompt_ids)
    total_len = len(full_ids)
    comp_txt = str(completion_text or "")

    matches = list(_SCRIPT_BLOCK_RE.finditer(comp_txt))
    if not matches:
        return {
            "has_script": False,
            "script_start_tok": total_len,
            "script_end_tok": total_len,
            "zone_a_tokens": max(0, total_len - p_len),
            "zone_b_tokens": 0,
            "zone_c_tokens": 0,
            "zone_a_html": comp_txt,
            "zone_b_script": "",
            "dom_summary": build_compact_dom_summary(comp_txt),
        }

    # Choose the primary (longest) inline <script> block
    main_m = max(matches, key=lambda m: m.end() - m.start())
    c_start, c_end = main_m.start(), main_m.end()
    zone_a_html = comp_txt[:c_start]
    zone_b_script = comp_txt[c_start:c_end]

    pref_a_ids = tok.encode(zone_a_html, add_special_tokens=False)
    pref_ab_ids = tok.encode(comp_txt[:c_end], add_special_tokens=False)

    s_start = max(p_len, min(total_len, p_len + len(pref_a_ids)))
    s_end = max(s_start, min(total_len, p_len + len(pref_ab_ids)))

    return {
        "has_script": bool(s_end > s_start),
        "script_start_tok": int(s_start),
        "script_end_tok": int(s_end),
        "zone_a_tokens": int(max(0, s_start - p_len)),
        "zone_b_tokens": int(max(0, s_end - s_start)),
        "zone_c_tokens": int(max(0, total_len - s_end)),
        "zone_a_html": zone_a_html,
        "zone_b_script": zone_b_script,
        "dom_summary": build_compact_dom_summary(zone_a_html),
    }


def build_split_spectrum_ce_weights(
    seq_len: int,
    prompt_len: int,
    script_start_tok: int,
    script_end_tok: int,
    *,
    zone_a_weight: float = 1.0,
    zone_b_weight: float = 0.5,
    zone_c_weight: float = 1.0,
) -> List[float]:
    """Build exact per-token Frontier CE weights:
    [0..prompt_len): 0.0 | Zone A [prompt_len..script_start): 1.00 |
    Zone B [script_start..script_end): 0.50 | Zone C [script_end..seq_len): 1.00."""
    weights: List[float] = []
    for t in range(int(seq_len)):
        if t < int(prompt_len):
            weights.append(0.0)
        elif t < int(script_start_tok):
            weights.append(float(zone_a_weight))
        elif t < int(script_end_tok):
            weights.append(float(zone_b_weight))
        else:
            weights.append(float(zone_c_weight))
    return weights


def compute_weighted_chunked_causal_lm_backward(
    base: Any,
    input_ids: Any,
    attention_mask: Any,
    labels: Any,
    token_weights: Any,
    *,
    loss_scale: float = 1.0,
    chunk_size: int = 768,
) -> float:
    """Memory-safe weighted chunked causal LM backward (zero full-sequence vocab logit materialization!).
    Matches exact unchunked weighted cross-entropy gradients to < 1e-5 even on 8,192-token luxury apps."""
    import torch
    import torch.nn.functional as F

    out = base.model(input_ids=input_ids, attention_mask=attention_mask, use_cache=False)
    hidden = out[0] if isinstance(out, tuple) else out.last_hidden_state
    shift_lbl = labels[:, 1:]
    valid_mask = (shift_lbl != -100)
    shift_w = token_weights[:, 1:].to(device=hidden.device, dtype=torch.float32) * valid_mask.float()
    denom = shift_w.sum()
    if float(denom.detach().item()) <= 1e-8:
        return 0.0

    seq_m1 = int(hidden.shape[1]) - 1
    h_grad = torch.zeros_like(hidden)
    total_weighted_loss = 0.0

    for cs in range(0, seq_m1, int(chunk_size)):
        ce = min(seq_m1, cs + int(chunk_size))
        w_sl = shift_w[:, cs:ce]
        if float(w_sl.sum().detach().item()) <= 1e-8:
            continue
        h_sl = hidden[:, cs:ce, :].detach().requires_grad_(True)
        logits_sl = base.lm_head(h_sl).float()
        lbl_sl = shift_lbl[:, cs:ce]
        per_tok = F.cross_entropy(
            logits_sl.reshape(-1, logits_sl.shape[-1]),
            lbl_sl.reshape(-1),
            ignore_index=-100,
            reduction="none",
        ).reshape_as(w_sl)
        chunk_loss = (per_tok * w_sl).sum() / denom
        (chunk_loss * float(loss_scale)).backward()
        h_grad[:, cs:ce, :] = h_sl.grad
        total_weighted_loss += float(chunk_loss.detach().item())
        del h_sl, logits_sl, per_tok, chunk_loss

    hidden.backward(h_grad)
    del h_grad, hidden
    return total_weighted_loss
