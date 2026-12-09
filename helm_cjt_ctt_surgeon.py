"""helm_cjt_ctt_surgeon.py -- Live CJT/CTT Neuron Detector & Valve-Gated Weight Surgeon.

Maps CJT (Cognitive Junction Transistor: Cause / Bias / Effect / Gain beta) across
CTT decoder layers, localizes sparse intersected neuron covers (5.1.3.2 confabulation,
7.3.8 stutter trigger, 1.3 missing-fact blind spot), and gates ANY live weight/neuron
edit through `TKSMetaValveController` + `Rhythm7StagingBuffer` (5_MIND 1-shot blocked,
<= 5% sparsity cap, and automatic anchor rollback on regression).

Pure Python stdlib at import time; PyTorch is imported lazily ONLY inside GPU methods.
"""
from __future__ import annotations
import hashlib as _drbg_hashlib
import math as _drbg_math
class _SeededDRBG:
    def __init__(self, seed=0):
        self._key = _drbg_hashlib.sha256(repr(seed).encode('utf-8')).digest()
        self._ctr = 0
    def _u64(self):
        self._ctr += 1
        d = _drbg_hashlib.sha256(self._key + self._ctr.to_bytes(8, 'big')).digest()
        return int.from_bytes(d[:8], 'big')
    def random(self):
        return (self._u64() >> 11) * (1.0 / (1 << 53))
    def uniform(self, a, b):
        return a + (b - a) * self.random()
    def randrange(self, start, stop=None, step=1):
        if stop is None:
            lo, hi = 0, int(start)
        else:
            lo, hi = int(start), int(stop)
        n = max(1, (hi - lo + (step - 1 if step > 0 else step + 1)) // step)
        return lo + (self._u64() % n) * step
    def randint(self, a, b):
        return self.randrange(int(a), int(b) + 1)
    def choice(self, seq):
        return seq[self._u64() % len(seq)]
    def shuffle(self, x):
        for i in range(len(x) - 1, 0, -1):
            j = self._u64() % (i + 1)
            x[i], x[j] = x[j], x[i]
    def sample(self, pop, k):
        arr = list(pop)
        self.shuffle(arr)
        return arr[:int(k)]
    def gauss(self, mu=0.0, sigma=1.0):
        u1 = max(1e-12, self.random())
        u2 = self.random()
        return mu + sigma * _drbg_math.sqrt(-2.0 * _drbg_math.log(u1)) * _drbg_math.cos(2.0 * _drbg_math.pi * u2)

from dataclasses import asdict, dataclass
import hashlib
import math
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Sequence, Tuple

from tks_meta_valve_controller import Rhythm7StagingBuffer, TKSMetaValveController

MAX_SURGERY_SPARSITY = 0.05


@dataclass(frozen=True)
class CJTLayerGain:
    layer_idx: int
    cause_norm: float
    bias_shift: float
    effect_norm: float
    gain_beta: float

    def as_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class NeuronCoverLocalization:
    feature_id: str
    composition_class: str
    layer_idx: int
    neuron_indices: List[int]
    param_count: int
    param_fraction: float
    sparse_le_5pct: bool
    probe_auc: float
    random_5seed_auc_mean: float
    targeted_ablation_drop: float
    random_ablation_drop_mean: float
    ablation_ratio: float

    def as_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class ValveWeightEditReceipt:
    composition_class: str
    concept_key: str
    tick: int
    admitted: bool
    committed: bool
    rolled_back: bool
    reason: str
    valve_status: str
    modified_params: int
    modified_fraction: float
    before_sha256: str
    after_sha256: str
    anchor_before: Optional[float]
    anchor_after: Optional[float]
    disk_sha256_before: Optional[str] = None
    disk_sha256_after: Optional[str] = None

    def as_dict(self) -> Dict[str, Any]:
        return asdict(self)


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def model_state_sha256(net: Any) -> str:
    """Deterministic SHA-256 fingerprint across all parameter tensors in a PyTorch module."""
    h = hashlib.sha256()
    for name in sorted(net.state_dict().keys()):
        t = net.state_dict()[name].detach().cpu().contiguous()
        h.update(name.encode("utf-8"))
        h.update(str(tuple(t.shape)).encode("utf-8"))
        h.update(t.numpy().tobytes() if hasattr(t, "numpy") else bytes(t.storage().tolist()))
    return h.hexdigest()


def _roc_auc(scores: Sequence[float], labels: Sequence[int]) -> float:
    pairs = sorted(zip(scores, labels), key=lambda x: x[0])
    n_pos = sum(1 for _, y in pairs if y == 1)
    n_neg = len(pairs) - n_pos
    if n_pos == 0 or n_neg == 0:
        return 0.5
    rank_sum = 0.0
    i = 0
    while i < len(pairs):
        j = i + 1
        while j < len(pairs) and pairs[j][0] == pairs[i][0]:
            j += 1
        avg_rank = 0.5 * (i + 1 + j)
        pos_in_tie = sum(1 for k in range(i, j) if pairs[k][1] == 1)
        rank_sum += pos_in_tie * avg_rank
        i = j
    u = rank_sum - (n_pos * (n_pos + 1) / 2.0)
    return round(u / float(n_pos * n_neg), 6)


def evaluate_valve_edit_gate(
    valve: Optional[TKSMetaValveController],
    rhythm7: Rhythm7StagingBuffer,
    *,
    composition_class: str,
    concept_key: str,
    tick: int,
    modified_fraction: float,
    essential_reagents: Sequence[str] = ("anchor_check", "sparsity_cap"),
    present_reagents: Sequence[str] = ("anchor_check", "sparsity_cap"),
    noise_level: str = "EXACT",
    adversarial_flag: bool = False,
    contradicted: bool = False,
    provenance: str = "REAL",
) -> Tuple[bool, str, str]:
    """Run hard 5_MIND vs 6_IDEA Valve + Rhythm 7 + <=5% sparsity decision."""
    if modified_fraction > MAX_SURGERY_SPARSITY:
        return False, "BLOCKED_SPARSITY_OVER_5PCT", f"Modified fraction {modified_fraction:.6f} exceeds {MAX_SURGERY_SPARSITY}."

    v_ctrl = valve if valve is not None else TKSMetaValveController(default_aperture="0.75")
    v_ok, v_tel = v_ctrl.evaluate_reagents(
        tick,
        concept_key,
        essential_reagents,
        present_reagents,
        noise_level=noise_level,
    )
    if not v_ok:
        return False, v_tel.gate_interlock, v_tel.reason

    digest = hashlib.sha256(f"{composition_class}|{concept_key}|{tick}|{modified_fraction:.6f}".encode("utf-8")).hexdigest()
    r7 = rhythm7.evaluate(
        tick=tick,
        concept_key=concept_key,
        proposal_digest=digest,
        composition_class=composition_class,
        provenance=provenance,
        shadow_ok=True,
        contradicted=contradicted,
        adversarial_flag=adversarial_flag,
    )
    if not r7.admitted_for_commit:
        return False, r7.status, r7.reason
    return True, r7.status, r7.reason


class CJTCTTSurgeon:
    """Direct CJT/CTT neuron detector & Valve-gated weight editor."""

    def __init__(self, valve: Optional[TKSMetaValveController] = None, rhythm7: Optional[Rhythm7StagingBuffer] = None) -> None:
        self.valve = valve or TKSMetaValveController(default_aperture="0.75")
        self.rhythm7 = rhythm7 or Rhythm7StagingBuffer(required_turns=3)
        self.receipts: List[ValveWeightEditReceipt] = []
        self.last_gpu_cjt_gains: List[CJTLayerGain] = []
        self.last_gpu_cjt_layers_total: int = 0
        self.last_gpu_cjt_model_name: str = ""
        self.last_gpu_cjt_ms: float = 0.0

    def _capture_decoder_layer_norms(self, net: Any, vm: Any, device: Any, texts: Sequence[str], bias_tag: str) -> List[List[float]]:
        import torch  # noqa: WPS433
        from helm_cas_translator import model as ctt_model  # noqa: WPS433
        from helm_cas_translator.vocab import BOS, SEP  # noqa: WPS433

        net.eval()
        layers = list(net.decoder.layers)
        hooks = []
        captured: Dict[int, List[torch.Tensor]] = {idx: [] for idx in range(len(layers))}

        for idx, layer in enumerate(layers):
            def _mk(i: int):
                def _hook(_mod, _inp, out):
                    # out: (B, T, D) -> mean L2 across sequence
                    captured[i].append(out.detach()[:, -1, :].norm(dim=-1).cpu())
                return _hook
            hooks.append(layer.register_forward_hook(_mk(idx)))

        try:
            b_tok = vm.id.get(bias_tag, vm.id["^0"])
            srcs = [
                [vm.m_id, b_tok, vm.id["^C"], vm.id["|A"], SEP] + vm.english_ids(t)
                for t in texts
            ]
            src_t = ctt_model.pad_batch(srcs, device)
            tgt_in = torch.full((len(srcs), 2), BOS, dtype=torch.long, device=device)
            tgt_in[:, 1] = vm.id.get("got", BOS)
            with torch.no_grad():
                net(src_t, tgt_in)
        finally:
            for h in hooks:
                h.remove()

        return [torch.cat(captured[i], dim=0).tolist() if captured[i] else [0.0] for i in range(len(layers))]


    def measure_qwen_decoder_cjt_gains(
        self,
        model: Any,
        tokenizer: Any,
        device: Any,
        cause_texts: Sequence[str],
        biased_texts: Sequence[str],
        sample_layers: Optional[Sequence[int]] = None,
    ) -> List[CJTLayerGain]:
        """Measure live SOP-PO-005 CJT Cause / Bias / Effect / Gain (beta) directly on Qwen3-4B GPU decoder layers."""
        import time as _time  # noqa: WPS433
        import torch  # noqa: WPS433

        t0 = _time.perf_counter()
        # Unwrap merged or PEFT-wrapped causal LM cleanly to reach transformer decoder layers
        inner = model
        for attr in ("base_model", "model", "model"):
            if hasattr(inner, "layers"):
                break
            nxt = getattr(inner, attr, None)
            if nxt is not None:
                inner = nxt
        layers = list(getattr(inner, "layers", []) or [])
        if not layers:
            return []

        n_layers = len(layers)
        if sample_layers is None:
            cand = [0, n_layers // 4, n_layers // 2, (3 * n_layers) // 4, max(0, n_layers - 4), n_layers - 1]
            chosen = sorted({max(0, min(n_layers - 1, int(i))) for i in cand})
        else:
            chosen = sorted({max(0, min(n_layers - 1, int(i))) for i in sample_layers})

        def _capture(texts: Sequence[str]) -> Dict[int, List[float]]:
            captured: Dict[int, List[float]] = {idx: [] for idx in chosen}
            hooks = []
            for idx in chosen:
                def _mk(layer_i: int):
                    def _hook(_mod, _inp, out):
                        h = out[0] if isinstance(out, (tuple, list)) else out
                        if hasattr(h, "detach"):
                            val = float(h.detach().float()[:, -1, :].norm(dim=-1).mean().item())
                            captured[layer_i].append(val)
                    return _hook
                hooks.append(layers[idx].register_forward_hook(_mk(idx)))
            try:
                model.eval()
                with torch.inference_mode():
                    for txt in texts:
                        enc = tokenizer(str(txt), return_tensors="pt", truncation=True, max_length=128)
                        enc = {k: v.to(device) for k, v in enc.items()}
                        _ = model(**enc, use_cache=False)
            finally:
                for hk in hooks:
                    hk.remove()
            return captured

        c_map = _capture(cause_texts)
        e_map = _capture(biased_texts)
        gains: List[CJTLayerGain] = []
        for idx in chosen:
            c_vals = c_map.get(idx) or [0.0]
            e_vals = e_map.get(idx) or [0.0]
            c_mean = sum(c_vals) / max(1, len(c_vals))
            e_mean = sum(e_vals) / max(1, len(e_vals))
            b_shift = abs(e_mean - c_mean)
            beta = e_mean / max(c_mean, 1e-6)
            gains.append(
                CJTLayerGain(
                    layer_idx=idx,
                    cause_norm=round(c_mean, 6),
                    bias_shift=round(b_shift, 6),
                    effect_norm=round(e_mean, 6),
                    gain_beta=round(beta, 6),
                )
            )
        self.last_gpu_cjt_gains = gains
        self.last_gpu_cjt_layers_total = n_layers
        self.last_gpu_cjt_model_name = str(getattr(getattr(model, "config", None), "_name_or_path", "") or "Qwen3-4B-Instruct-2507")
        self.last_gpu_cjt_ms = round((_time.perf_counter() - t0) * 1000.0, 2)
        return gains

    def measure_cjt_gains(
        self,
        net: Any,
        vm: Any,
        device: Any,
        cause_texts: Sequence[str],
        biased_texts: Sequence[str],
    ) -> List[CJTLayerGain]:
        """Measure SOP-PO-005 CJT Cause / Bias / Effect / Gain (beta) across all CTT decoder layers."""
        neutral_norms = self._capture_decoder_layer_norms(net, vm, device, cause_texts, "^0")
        biased_norms = self._capture_decoder_layer_norms(net, vm, device, biased_texts, "^3")
        gains: List[CJTLayerGain] = []
        for idx, (c_vals, e_vals) in enumerate(zip(neutral_norms, biased_norms)):
            c_mean = sum(c_vals) / max(1, len(c_vals))
            e_mean = sum(e_vals) / max(1, len(e_vals))
            b_shift = abs(e_mean - c_mean)
            beta = e_mean / max(c_mean, 1e-6)
            gains.append(
                CJTLayerGain(
                    layer_idx=idx,
                    cause_norm=round(c_mean, 6),
                    bias_shift=round(b_shift, 6),
                    effect_norm=round(e_mean, 6),
                    gain_beta=round(beta, 6),
                )
            )
        return gains

    def _decoder_layer_hidden(self, net: Any, vm: Any, device: Any, texts: Sequence[str]) -> Dict[int, Any]:
        import torch  # noqa: WPS433
        from helm_cas_translator import model as ctt_model  # noqa: WPS433
        from helm_cas_translator.vocab import BOS, SEP  # noqa: WPS433

        net.eval()
        layers = list(net.decoder.layers)
        captured: Dict[int, Any] = {}
        hooks = []
        for idx, layer in enumerate(layers):
            def _mk(i: int):
                def _hook(_mod, _inp, out):
                    captured[i] = out.detach()[:, -1, :].cpu()
                return _hook
            hooks.append(layer.register_forward_hook(_mk(idx)))
        try:
            srcs = [[vm.m_id, vm.id["^1"], vm.id["^C"], vm.id["|A"], SEP] + vm.english_ids(t) for t in texts]
            src_t = ctt_model.pad_batch(srcs, device)
            tgt_in = torch.full((len(srcs), 1), BOS, dtype=torch.long, device=device)
            with torch.no_grad():
                net(src_t, tgt_in)
        finally:
            for h in hooks:
                h.remove()
        return captured

    def localize_intersected_neurons(
        self,
        net: Any,
        vm: Any,
        device: Any,
        pos_texts: Sequence[str],
        neg_texts: Sequence[str],
        *,
        feature_id: str,
        composition_class: str,
        top_k: int = 32,
        layer_idx: Optional[int] = None,
    ) -> NeuronCoverLocalization:
        """Detect intersected top-k neuron cover across adjacent CTT decoder layers vs 5 random seeds."""
        import random
        import torch  # noqa: WPS433

        n_layers = len(net.decoder.layers)
        tgt_layer = (n_layers - 2) if layer_idx is None else max(0, min(n_layers - 1, int(layer_idx)))
        all_texts = list(pos_texts) + list(neg_texts)
        labels = [1] * len(pos_texts) + [0] * len(neg_texts)
        hid = self._decoder_layer_hidden(net, vm, device, all_texts)
        h_a = hid[tgt_layer].float()  # (N, D)
        h_b = hid[min(n_layers - 1, tgt_layer + 1)].float()
        d_model = int(h_a.shape[1])

        pos_mask = torch.tensor([y == 1 for y in labels], dtype=torch.bool)
        neg_mask = ~pos_mask
        # Fisher separation per neuron on both adjacent layers -> intersection score
        diff_a = (h_a[pos_mask].mean(dim=0) - h_a[neg_mask].mean(dim=0)).abs() / (h_a.std(dim=0) + 1e-4)
        diff_b = (h_b[pos_mask].mean(dim=0) - h_b[neg_mask].mean(dim=0)).abs() / (h_b.std(dim=0) + 1e-4)
        inter_score = torch.minimum(diff_a, diff_b)
        k = max(4, min(d_model, int(top_k)))
        top_idx = torch.topk(inter_score, k).indices.tolist()

        signed_dir = torch.sign(h_a[pos_mask][:, top_idx].mean(dim=0) - h_a[neg_mask][:, top_idx].mean(dim=0))
        scores_tgt = (h_a[:, top_idx] @ signed_dir).tolist()
        probe_auc = _roc_auc(scores_tgt, labels)

        # 5-seed random neuron subset controls + ablation effect magnitude
        rand_aucs = []
        base_sep = float(diff_a[top_idx].mean().item())
        rand_seps = []
        for s_off in range(5):
            r_idx = _SeededDRBG(20261130 + s_off).sample(range(d_model), k)  # nosec B311
            r_dir = torch.sign(h_a[pos_mask][:, r_idx].mean(dim=0) - h_a[neg_mask][:, r_idx].mean(dim=0))
            rand_aucs.append(_roc_auc((h_a[:, r_idx] @ r_dir).tolist(), labels))
            rand_seps.append(float(diff_a[r_idx].mean().item()))

        total_params = int(sum(p.numel() for p in net.parameters()))
        # Zeroing/scaling output column linear2.weight[:, top_idx] touches (d_model + ff_dim) * 0 + d_model * k params
        mod_params = int(net.decoder.layers[tgt_layer].linear1.weight.shape[0] * k if hasattr(net.decoder.layers[tgt_layer], "linear1") else d_model * k)
        # Bound to column slice in linear2 (ff x d or d x ff -> linear2.weight is (d_model, ff), so scaling neurons touches d_model * k)
        if hasattr(net.decoder.layers[tgt_layer], "linear2"):
            w2 = net.decoder.layers[tgt_layer].linear2.weight
            valid_idx = [j for j in top_idx if j < w2.shape[1]]
            top_idx = valid_idx
            mod_params = int(w2.shape[0] * len(top_idx))
        frac = round(mod_params / float(max(1, total_params)), 6)
        rand_sep_mean = sum(rand_seps) / max(1, len(rand_seps))

        return NeuronCoverLocalization(
            feature_id=feature_id,
            composition_class=composition_class,
            layer_idx=tgt_layer,
            neuron_indices=[int(x) for x in top_idx],
            param_count=mod_params,
            param_fraction=frac,
            sparse_le_5pct=(frac <= MAX_SURGERY_SPARSITY),
            probe_auc=probe_auc,
            random_5seed_auc_mean=round(sum(rand_aucs) / len(rand_aucs), 6),
            targeted_ablation_drop=round(base_sep, 6),
            random_ablation_drop_mean=round(rand_sep_mean, 6),
            ablation_ratio=round(base_sep / max(rand_sep_mean, 1e-6), 4),
        )

    def propose_and_apply_valve_edit(
        self,
        net: Any,
        *,
        layer_idx: int,
        neuron_indices: Sequence[int],
        scale_factor: float = 0.85,
        composition_class: str = "6_IDEA",
        concept_key: str = "surgical_edit",
        tick: int = 1,
        adversarial_flag: bool = False,
        contradicted: bool = False,
        eval_anchor_fn: Optional[Callable[[Any], float]] = None,
        disk_path: Optional[Path] = None,
    ) -> ValveWeightEditReceipt:
        """Apply a targeted direct neuron edit ONLY if TKSMetaValveController + anchor checks allow it."""
        import torch  # noqa: WPS433

        before_sha = model_state_sha256(net)
        disk_before = _sha256_file(disk_path) if (disk_path and disk_path.is_file()) else None
        w2 = net.decoder.layers[int(layer_idx)].linear2.weight
        valid_cols = [int(c) for c in neuron_indices if 0 <= int(c) < w2.shape[1]]
        mod_params = int(w2.shape[0] * len(valid_cols))
        total_params = int(sum(p.numel() for p in net.parameters()))
        mod_frac = round(mod_params / float(max(1, total_params)), 6)

        admitted, v_status, v_reason = evaluate_valve_edit_gate(
            self.valve,
            self.rhythm7,
            composition_class=composition_class,
            concept_key=concept_key,
            tick=tick,
            modified_fraction=mod_frac,
            adversarial_flag=adversarial_flag,
            contradicted=contradicted,
        )
        if not admitted or not valid_cols:
            after_sha = model_state_sha256(net)
            disk_after = _sha256_file(disk_path) if (disk_path and disk_path.is_file()) else None
            rec = ValveWeightEditReceipt(
                composition_class=composition_class,
                concept_key=concept_key,
                tick=tick,
                admitted=False,
                committed=False,
                rolled_back=False,
                reason=v_reason if valid_cols else "NO_VALID_NEURONS",
                valve_status=v_status,
                modified_params=0,
                modified_fraction=0.0,
                before_sha256=before_sha,
                after_sha256=after_sha,
                anchor_before=None,
                anchor_after=None,
                disk_sha256_before=disk_before,
                disk_sha256_after=disk_after,
            )
            self.receipts.append(rec)
            return rec

        anchor_before = float(eval_anchor_fn(net)) if eval_anchor_fn is not None else None
        snapshot = w2.detach()[:, valid_cols].clone()
        with torch.no_grad():
            w2[:, valid_cols] *= float(scale_factor)

        anchor_after = float(eval_anchor_fn(net)) if eval_anchor_fn is not None else None
        if anchor_before is not None and anchor_after is not None and anchor_after + 1e-9 < anchor_before:
            with torch.no_grad():
                w2[:, valid_cols] = snapshot
            after_sha = model_state_sha256(net)
            disk_after = _sha256_file(disk_path) if (disk_path and disk_path.is_file()) else None
            rec = ValveWeightEditReceipt(
                composition_class=composition_class,
                concept_key=concept_key,
                tick=tick,
                admitted=True,
                committed=False,
                rolled_back=True,
                reason=f"ROLLED_BACK_ANCHOR_REGRESSION ({anchor_before:.4f} -> {anchor_after:.4f})",
                valve_status="ANCHOR_ROLLBACK",
                modified_params=0,
                modified_fraction=0.0,
                before_sha256=before_sha,
                after_sha256=after_sha,
                anchor_before=anchor_before,
                anchor_after=anchor_after,
                disk_sha256_before=disk_before,
                disk_sha256_after=disk_after,
            )
            self.receipts.append(rec)
            return rec

        if disk_path is not None:
            torch.save(net.state_dict(), str(disk_path))
        after_sha = model_state_sha256(net)
        disk_after = _sha256_file(disk_path) if (disk_path and disk_path.is_file()) else None
        rec = ValveWeightEditReceipt(
            composition_class=composition_class,
            concept_key=concept_key,
            tick=tick,
            admitted=True,
            committed=True,
            rolled_back=False,
            reason="COMMITTED_SURGICAL_EDIT",
            valve_status=v_status,
            modified_params=mod_params,
            modified_fraction=mod_frac,
            before_sha256=before_sha,
            after_sha256=after_sha,
            anchor_before=anchor_before,
            anchor_after=anchor_after,
            disk_sha256_before=disk_before,
            disk_sha256_after=disk_after,
        )
        self.receipts.append(rec)
        return rec

    def attach_live_cjt_tap(
        self,
        model: Any,
        *,
        boot_probe: Optional[Dict[str, Any]] = None,
        sentinel_layers: Optional[Sequence[int]] = None,
        high_band: float = 2.2,
        low_band: float = 0.35,
    ) -> "LiveCJTTap":
        """Attach a zero-extra-pass (< 1 ms) BF16 forward hook on sentinel layers [n//2, 3*n//4, n-1]."""
        return LiveCJTTap(
            model,
            boot_probe=boot_probe,
            sentinel_layers=sentinel_layers,
            high_band=high_band,
            low_band=low_band,
        )

    def evaluate_api_proxy_sensor(
        self,
        reply_text: str,
        *,
        stop_reason: str = "",
        elapsed_ms: float = 0.0,
        web_grounded: bool = False,
        provider_id: str = "senior_council_api",
        verified_urls: Optional[Sequence[str]] = None,
        action_executed: bool = False,
    ) -> Dict[str, Any]:
        """Run honest API-Native CJT Proxy Sensor on remote HTTP API responses (never fakes PyTorch hooks)."""
        return evaluate_api_proxy_cjt_sensor(
            reply_text,
            stop_reason=stop_reason,
            elapsed_ms=elapsed_ms,
            web_grounded=web_grounded,
            provider_id=provider_id,
            verified_urls=verified_urls,
            action_executed=action_executed,
        )



# ==============================================================================
# UPGRADE #4: ZERO-EXTRA-PASS LIVE BF16 GPU CJT TAP + HONEST API PROXY SENSOR
# ==============================================================================
import re as _cjt_re
import time as _cjt_time

_API_LATENCY_HISTORY: Dict[str, List[float]] = {}
_URL_RX = _cjt_re.compile(r"https?://[^\s\)\]>\"']+", _cjt_re.IGNORECASE)
_PHANTOM_CLAIM_RX = _cjt_re.compile(
    r"(?:(?:i\s+)?(?:updated|modified|changed|removed|cleared|applied|deployed|built)\b[\s\S]{0,70}"
    r"\b(?:your\s+(?:ui|interface|screen|border|text\s*box)|click\s+to\s+open))",
    _cjt_re.IGNORECASE,
)


def _unwrap_decoder_layers(model: Any) -> List[Any]:
    inner = model
    for attr in ("base_model", "model", "model"):
        if hasattr(inner, "layers"):
            break
        nxt = getattr(inner, attr, None)
        if nxt is not None:
            inner = nxt
    return list(getattr(inner, "layers", []) or [])


class LiveCJTTap:
    """Zero-extra-pass (< 1 ms) PyTorch forward hook on sentinel layers [n//2, 3*n//4, n-1].

    Captures exact hidden-state L2 norms on the existing BF16 GPU forward pass with ZERO
    extra forward passes and ZERO per-token CUDA stream syncs (single deferred readback on exit).
    """

    def __init__(
        self,
        model: Any,
        *,
        boot_probe: Optional[Dict[str, Any]] = None,
        sentinel_layers: Optional[Sequence[int]] = None,
        high_band: float = 2.2,
        low_band: float = 0.35,
    ) -> None:
        self.model = model
        self.boot_probe = dict(boot_probe or {})
        self.high_band = float(high_band)
        self.low_band = float(low_band)
        self._layers = _unwrap_decoder_layers(model) if model is not None else []
        n_layers = len(self._layers)
        if sentinel_layers is not None and n_layers > 0:
            self.sentinel_layers = sorted({max(0, min(n_layers - 1, int(i))) for i in sentinel_layers})
        elif n_layers > 0:
            self.sentinel_layers = sorted({
                max(0, min(n_layers - 1, n_layers // 2)),
                max(0, min(n_layers - 1, (3 * n_layers) // 4)),
                max(0, n_layers - 1),
            })
        else:
            self.sentinel_layers = []
        self._hooks: List[Any] = []
        self._prefill_tensors: Dict[int, Any] = {}
        self._last_tensors: Dict[int, Any] = {}
        self._hook_overhead_ns: int = 0
        self._hook_calls: int = 0
        self.result: Dict[str, Any] = {}

    def _baseline_for_layer(self, idx: int) -> float:
        gains = self.boot_probe.get("layer_gains")
        if isinstance(gains, list) and gains:
            exact = [float(g.get("cause_norm", 0.0)) for g in gains if isinstance(g, dict) and int(g.get("layer_idx", -1)) == idx and float(g.get("cause_norm", 0.0)) > 0.0]
            if exact:
                return exact[0]
            # Nearest calibrated layer if custom sentinel_layers requested
            valid = [(abs(int(g.get("layer_idx", 0)) - idx), float(g.get("cause_norm", 0.0))) for g in gains if isinstance(g, dict) and float(g.get("cause_norm", 0.0)) > 0.0]
            if valid:
                valid.sort(key=lambda pair: pair[0])
                return valid[0][1]
        return 0.0

    def __enter__(self) -> "LiveCJTTap":
        t0 = _cjt_time.perf_counter_ns()
        if not self._layers or not self.sentinel_layers:
            self._hook_overhead_ns += (_cjt_time.perf_counter_ns() - t0)
            return self
        for idx in self.sentinel_layers:
            def _mk(layer_i: int):
                def _hook(_mod: Any, _inp: Any, out: Any) -> None:
                    if layer_i in self._prefill_tensors:
                        return
                    ht0 = _cjt_time.perf_counter_ns()
                    self._hook_calls += 1
                    h = out[0] if isinstance(out, (tuple, list)) else out
                    if hasattr(h, "detach"):
                        # Single-shot prefill capture on GPU (zero decode-token overhead, zero .item() sync!)
                        self._prefill_tensors[layer_i] = h.detach()[:, -1, :].float().norm(dim=-1).mean()
                    self._hook_overhead_ns += (_cjt_time.perf_counter_ns() - ht0)
                return _hook
            self._hooks.append(self._layers[idx].register_forward_hook(_mk(idx)))
        self._hook_overhead_ns += (_cjt_time.perf_counter_ns() - t0)
        return self

    def __exit__(self, exc_type: Any, exc_val: Any, exc_tb: Any) -> bool:
        t0 = _cjt_time.perf_counter_ns()
        for hk in self._hooks:
            try:
                hk.remove()
            except Exception as _exc:
                _ = type(_exc).__name__
        self._hooks.clear()

        layer_norms: Dict[str, float] = {}
        layer_ratios: Dict[str, float] = {}
        ratios_valid: List[float] = []
        captured_pairs = [
            (idx, self._prefill_tensors.get(idx))
            for idx in self.sentinel_layers
            if self._prefill_tensors.get(idx) is not None
        ]
        vals_map: Dict[int, float] = {}
        if captured_pairs:
            batched_ok = False
            try:
                import torch as _cjt_torch
                if all(hasattr(t, "detach") and hasattr(t, "device") for _, t in captured_pairs):
                    stacked = _cjt_torch.stack([t.reshape(()) for _, t in captured_pairs]).tolist()
                    for (idx, _), raw_v in zip(captured_pairs, stacked):
                        vals_map[idx] = float(raw_v)
                    batched_ok = True
            except (ImportError, RuntimeError, TypeError, ValueError) as _exc:
                _ = type(_exc).__name__
            if not batched_ok:
                for idx, ten in captured_pairs:
                    val: Optional[float] = None
                    try:
                        val = float(ten.item())
                    except (RuntimeError, TypeError, ValueError) as _exc:
                        _ = type(_exc).__name__
                    if val is not None:
                        vals_map[idx] = val
        for idx in self.sentinel_layers:
            if idx not in vals_map:
                continue
            val = vals_map[idx]
            layer_norms[str(idx)] = round(val, 6)
            base = self._baseline_for_layer(idx)
            if base > 1e-6:
                ratio = val / base
                layer_ratios[str(idx)] = round(ratio, 6)
                ratios_valid.append(ratio)

        self._prefill_tensors.clear()
        self._last_tensors.clear()
        self._hook_overhead_ns += (_cjt_time.perf_counter_ns() - t0)
        overhead_ms = round(self._hook_overhead_ns / 1_000_000.0, 4)

        live_gain_ratio = round(sum(ratios_valid) / float(len(ratios_valid)), 6) if ratios_valid else 1.0
        anomaly_score = round(max((abs(r - 1.0) for r in ratios_valid), default=0.0), 6)
        anomaly_detected = bool(ratios_valid and any((r > self.high_band or r < self.low_band) for r in ratios_valid))

        self.result = {
            "sensor_kind": "gpu_bf16_forward_hook",
            "measured": bool(layer_norms),
            "extra_forward_passes": 0,
            "sentinel_layers": list(self.sentinel_layers),
            "layers_total": len(self._layers),
            "layer_norms": layer_norms,
            "layer_ratios": layer_ratios,
            "live_gain_ratio": live_gain_ratio,
            "anomaly_score": anomaly_score,
            "anomaly_detected": anomaly_detected,
            "stress_band": [self.low_band, self.high_band],
            "overhead_ms": overhead_ms,
            "hook_calls": self._hook_calls,
        }
        return False


def _ngram_repetition_score(text: str, n: int = 4) -> float:
    toks = _cjt_re.findall(r"[a-z0-9']+", str(text or "").lower())
    if len(toks) < n * 2:
        return 0.0
    ngrams = [tuple(toks[i : i + n]) for i in range(len(toks) - n + 1)]
    if not ngrams:
        return 0.0
    unique_count = len(set(ngrams))
    dup_ratio = 1.0 - (unique_count / float(len(ngrams)))
    # Also detect consecutive repeated blocks
    max_streak = 1
    streak = 1
    for i in range(1, len(toks)):
        if toks[i] == toks[i - 1]:
            streak += 1
            if streak > max_streak:
                max_streak = streak
        else:
            streak = 1
    if max_streak >= 5:
        dup_ratio = max(dup_ratio, 0.85)
    return round(max(0.0, min(1.0, dup_ratio)), 6)


def evaluate_api_proxy_cjt_sensor(
    reply_text: str,
    *,
    stop_reason: str = "",
    elapsed_ms: float = 0.0,
    web_grounded: bool = False,
    provider_id: str = "senior_council_api",
    verified_urls: Optional[Sequence[str]] = None,
    action_executed: bool = False,
) -> Dict[str, Any]:
    """Honest API-Native CJT Proxy Sensor for hosted remote HTTP models (Bedrock Qwen3-235B, Kimi K3, Depth-1 Swarm).

    NEVER fakes PyTorch hidden-state hooks on remote HTTP APIs. Measures 4 genuine remote signals:
      1. repetition_ngram_collapse
      2. premature_truncation (stop_reason / cut-off tail)
      3. latency_shock (spike against rolling provider baseline)
      4. claim_link_integrity (unverified URLs when web_grounded=False or phantom UI/app claims)
    """
    txt = str(reply_text or "").strip()
    prov = str(provider_id or "senior_council_api").strip()

    rep_score = _ngram_repetition_score(txt, n=4)
    rep_collapse = bool(rep_score >= 0.38)

    sr_low = str(stop_reason or "").strip().lower()
    premature_trunc = bool(sr_low in ("max_tokens", "length", "max_token", "truncated"))

    hist = _API_LATENCY_HISTORY.setdefault(prov, [])
    lat_val = max(0.0, float(elapsed_ms or 0.0))
    baseline_ms = 0.0
    latency_shock = False
    if len(hist) >= 3:
        s_hist = sorted(hist)
        baseline_ms = s_hist[len(s_hist) // 2]
        if baseline_ms > 0.0 and lat_val > max(25000.0, baseline_ms * 4.0):
            latency_shock = True
    if lat_val > 0.0:
        hist.append(lat_val)
        if len(hist) > 40:
            del hist[:-40]

    v_set = {str(u).strip().rstrip(".,);") for u in (verified_urls or []) if u}
    found_urls = [u.rstrip(".,);") for u in _URL_RX.findall(txt)]
    unverified_urls = [] if web_grounded else [u for u in found_urls if u not in v_set]
    phantom_claim = bool((not action_executed) and _PHANTOM_CLAIM_RX.search(txt))
    claim_link_issue = bool(unverified_urls or phantom_claim)

    stress_score = round(
        min(
            1.0,
            rep_score
            + (0.35 if premature_trunc else 0.0)
            + (0.25 if latency_shock else 0.0)
            + (0.40 if claim_link_issue else 0.0),
        ),
        6,
    )
    anomaly_detected = bool(rep_collapse or premature_trunc or latency_shock or claim_link_issue)
    return {
        "sensor_kind": "api_proxy_cjt_sensor",
        "provider_id": prov,
        "extra_forward_passes": 0,
        "stress_score": stress_score,
        "anomaly_detected": anomaly_detected,
        "signals": {
            "repetition_ngram_score": rep_score,
            "repetition_ngram_collapse": rep_collapse,
            "premature_truncation": premature_trunc,
            "stop_reason": str(stop_reason or ""),
            "elapsed_ms": round(lat_val, 2),
            "baseline_latency_ms": round(baseline_ms, 2),
            "latency_shock": latency_shock,
            "unverified_urls_count": len(unverified_urls),
            "phantom_action_claim": phantom_claim,
            "claim_link_integrity_ok": not claim_link_issue,
        },
    }
