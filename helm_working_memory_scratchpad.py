"""helm_working_memory_scratchpad.py -- Phase 4 Glass-Box 16-Slot Working-Memory Scratchpad for CTTModel.

Pure Python standard library at top level (ZERO top-level torch or numpy imports!).
Lazy PyTorch external wrapper (`CTTWorkingMemoryModel`) plugs strictly between `CTTModel.encode`
and `CTTModel.decode_logp` with ZERO edits to frozen `helm_cas_translator/model.py`.

Guardrails:
1. Default-OFF switch: `HELM_WORKING_MEMORY_SCRATCHPAD` (`0` / OFF by default). When OFF, `CTTModel`,
   `assert_parameter_count()`, and every existing checkpoint behave bit-for-bit identically.
2. NEURAL NET LEARNS IT: Zero Python solver or calculator calls during live inference.
3. Read-Only Locked-Fact Bank: `mem` from `base.encode(src)` stays strictly read-only across all ticks;
   pointer/copy attention (`base.copy_w`, `base.gate`) stays masked strictly to `0..len(src)-1`.
4. Dedicated 16-Slot `M_work` (`0..3` Anchor, `4..11` Work, `12..15` Check/Gluing/Halt), freshly CLEARed
   per query (zero cross-turn bleed).
5. One lightweight shared-weight recurrent ScratchpadBlock (`T in 0..8`) governed by
   `tks_meta_valve_controller.ClampedOscillator` + hard ceiling `T_max = 8`.
6. Zero-Init Residual Gate (`work_gate = 0.0` at Step 0) for single-pass `[mem, M_work]` decoder
   cross-attention: Step 0 is 100% bit-for-bit identical to frozen `CTTModel`.
7. Glass-Box 2-Prefix Readout using existing vocab tokens (`|E` Silent Fast Mode, `|A` Glass-Box Peek
   Mode — 0 new vocabulary tokens) decoded from the EXACT SAME final `[mem, M_work]`.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
from fractions import Fraction
import math
import os
from typing import Any, Dict, List, Optional, Sequence, Tuple

from tks_meta_valve_controller import ClampedOscillator

ENV_WORKING_MEMORY_SCRATCHPAD = "HELM_WORKING_MEMORY_SCRATCHPAD"

# Dedicated 16-slot functional partition (0..15)
SLOTS_TOTAL: int = 16
SLOTS_ANCHOR: Tuple[int, int] = (0, 4)    # Slots 0..3:  Facts Anchor Bank (read-mostly summary)
SLOTS_WORK: Tuple[int, int] = (4, 12)     # Slots 4..11: Work Bank (running path cost, hops, carries)
SLOTS_CHECK: Tuple[int, int] = (12, 16)   # Slots 12..15: Check / Gluing / Halt Bank (3-valued Topos + halt)

# Hard Meta-Valve tick ceiling
DEFAULT_T_MAX: int = 8

# Existing vocab tags (0 new vocabulary tokens; verified in ctt.vocab/1 size=8,349)
PREFIX_A_SILENT_TOKEN: str = "|E"
PREFIX_B_PEEK_TOKEN: str = "|A"

# 3-valued Noetic Topos check indices on Slots 12..15 head output
CHECK_IDX_SETTLED: int = 0
CHECK_IDX_CONTRADICTION_CLASH: int = 1
CHECK_IDX_MISSING_INFO_UNDETERMINED: int = 2
CHECK_IDX_HALT: int = 3

CHECK_LABEL_NAMES: Tuple[str, str, str] = (
    "SETTLED",
    "CONTRADICTION_CLASH",
    "MISSING_INFO_UNDETERMINED",
)

# Gradual fading curriculum stages (Phase 4A warmup -> Phase 4B 25% -> 50% -> 75% -> 100% silent)
DEFAULT_FADING_STAGES: Tuple[Tuple[str, float, float, float, float], ...] = (
    # (stage_name, end_fraction, silent_ratio, alpha_peek, beta_check)
    ("phase4a_warmup", 0.25, 0.25, 1.00, 0.30),
    ("phase4b_fade_50", 0.50, 0.50, 0.75, 0.30),
    ("phase4b_fade_75", 0.75, 0.75, 0.60, 0.30),
    ("phase4b_fade_100", 1.00, 1.00, 0.50, 0.30),
)


def is_working_memory_enabled(value: Optional[Any] = None) -> bool:
    """Default-OFF safety switch for HELM_WORKING_MEMORY_SCRATCHPAD."""
    if value is not None:
        if isinstance(value, bool):
            return value
        raw = str(value).strip().upper()
    else:
        raw = (os.environ.get(ENV_WORKING_MEMORY_SCRATCHPAD) or "").strip().upper()
    return raw in {"1", "ON", "TRUE", "YES"}


@dataclass(frozen=True)
class WorkingMemoryConfig:
    d_model: int = 512
    heads: int = 8
    ff_dim: int = 1024
    n_slots: int = SLOTS_TOTAL
    t_max: int = DEFAULT_T_MAX
    dropout: float = 0.1
    halt_threshold: float = 0.75
    settle_threshold: float = 0.70
    abstain_threshold: float = 0.70
    anchor_update_scale: float = 0.25
    alpha_peek: float = 0.50
    beta_check: float = 0.30

    def validate(self) -> None:
        if self.n_slots != SLOTS_TOTAL:
            raise ValueError(f"Phase 4 requires exactly {SLOTS_TOTAL} slots, got {self.n_slots}")
        if not (0 <= self.t_max <= DEFAULT_T_MAX):
            raise ValueError(f"t_max must be in [0, {DEFAULT_T_MAX}], got {self.t_max}")
        if self.d_model <= 0 or self.heads <= 0 or (self.d_model % self.heads != 0):
            raise ValueError(f"Invalid d_model={self.d_model}, heads={self.heads}")
        if self.ff_dim <= 0:
            raise ValueError(f"ff_dim must be > 0, got {self.ff_dim}")

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


def slot_bank_map() -> Dict[str, Tuple[int, int]]:
    """Return canonical non-overlapping 3-bank partition covering slots 0..15."""
    return {
        "facts_anchor": SLOTS_ANCHOR,
        "work": SLOTS_WORK,
        "check_gluing_halt": SLOTS_CHECK,
    }


def validate_slot_banks() -> bool:
    """Assert exact coverage of slots 0..15 with zero overlap and zero gaps."""
    covered: List[int] = []
    for lo, hi in slot_bank_map().values():
        if not (0 <= lo < hi <= SLOTS_TOTAL):
            raise ValueError('Assertion check failed')
        covered.extend(range(lo, hi))
    if not (sorted(covered) == list(range(SLOTS_TOTAL))):
        raise ValueError('Assertion check failed')
    return True


def working_memory_extra_params(
    d_model: int = 512,
    heads: int = 8,
    ff_dim: int = 1024,
    n_slots: int = SLOTS_TOTAL,
    t_max: int = DEFAULT_T_MAX,
) -> Dict[str, int]:
    """Exact closed-form parameter count of the 1-layer shared-weight scratchpad wrapper."""
    if d_model % heads != 0:
        raise ValueError("d_model must be divisible by heads")
    init_slots = n_slots * d_model
    tick_emb = (t_max + 1) * d_model
    # Cross-attention (M_work -> mem): in_proj (3*d*d + 3*d) + out_proj (d*d + d) + 2 LayerNorms (q, kv)
    cross_mha = (3 * d_model * d_model + 3 * d_model) + (d_model * d_model + d_model)
    cross_ln = 2 * (2 * d_model)
    # Self-attention (M_work -> M_work): in_proj + out_proj + 1 LayerNorm
    self_mha = (3 * d_model * d_model + 3 * d_model) + (d_model * d_model + d_model)
    self_ln = 2 * d_model
    # Compact FFN: linear1 (d->ff) + linear2 (ff->d) + 1 LayerNorm
    ffn = (d_model * ff_dim + ff_dim) + (ff_dim * d_model + d_model)
    ffn_ln = 2 * d_model
    # Final norm on M_work + zero-init residual gate (1 scalar) + bank scale (3 scalars)
    final_ln = 2 * d_model
    gates = 1 + 3
    # Check / Gluing / Halt readout head on flattened Slots 12..15 (4 * d_model -> 4)
    check_in = (SLOTS_CHECK[1] - SLOTS_CHECK[0]) * d_model
    check_head = check_in * 4 + 4
    total = (
        init_slots
        + tick_emb
        + cross_mha
        + cross_ln
        + self_mha
        + self_ln
        + ffn
        + ffn_ln
        + final_ln
        + gates
        + check_head
    )
    return {
        "init_slots": init_slots,
        "tick_emb": tick_emb,
        "cross_attn": cross_mha + cross_ln,
        "self_attn": self_mha + self_ln,
        "ffn": ffn + ffn_ln,
        "final_ln": final_ln,
        "gates": gates,
        "check_head": check_head,
        "total_extra_params": total,
    }


@dataclass(frozen=True)
class FadingStage:
    stage_name: str
    step: int
    total_steps: int
    progress: float
    silent_ratio: float
    alpha_peek: float
    beta_check: float


class FadingCurriculumSchedule:
    """Gradual fading schedule: Phase 4A warmup (25%) -> Phase 4B (50% -> 75% -> 100% silent), L_peek always active."""

    def __init__(
        self,
        total_steps: int,
        stages: Sequence[Tuple[str, float, float, float, float]] = DEFAULT_FADING_STAGES,
    ) -> None:
        if total_steps <= 0:
            raise ValueError(f"total_steps must be > 0, got {total_steps}")
        self.total_steps = int(total_steps)
        self.stages = tuple(stages)

    def stage_at(self, step: int) -> FadingStage:
        s = max(0, min(int(step), self.total_steps))
        prog = float(s) / float(self.total_steps)
        for name, end_frac, silent_ratio, alpha_peek, beta_check in self.stages:
            if prog <= end_frac or name == self.stages[-1][0]:
                return FadingStage(
                    stage_name=name,
                    step=s,
                    total_steps=self.total_steps,
                    progress=prog,
                    silent_ratio=float(silent_ratio),
                    alpha_peek=float(alpha_peek),
                    beta_check=float(beta_check),
                )
        last = self.stages[-1]
        return FadingStage(last[0], s, self.total_steps, prog, float(last[2]), float(last[3]), float(last[4]))

    def use_silent_for_slot(self, step: int, slot_index: int, batch_size: int) -> bool:
        """Deterministic per-batch silent/visible split matching the current fading ratio."""
        st = self.stage_at(step)
        n_silent = int(round(st.silent_ratio * max(1, int(batch_size))))
        return int(slot_index) < n_silent


class MetaValveTickBudget:
    """Bounded adaptive thinking controller pairing ClampedOscillator with hard ceiling T_max <= 8."""

    def __init__(
        self,
        *,
        t_max: int = DEFAULT_T_MAX,
        halt_threshold: float = 0.75,
        settle_threshold: float = 0.70,
        abstain_threshold: float = 0.70,
    ) -> None:
        if not (0 <= t_max <= DEFAULT_T_MAX):
            raise ValueError(f"t_max must be in [0, {DEFAULT_T_MAX}], got {t_max}")
        self.t_max = int(t_max)
        self.halt_threshold = float(halt_threshold)
        self.settle_threshold = float(settle_threshold)
        self.abstain_threshold = float(abstain_threshold)

    def new_oscillator(self) -> ClampedOscillator:
        """Fresh oscillator per query (zero cross-turn bleed)."""
        return ClampedOscillator(
            max_energy=Fraction(1, 1),
            min_energy=Fraction(0, 1),
            max_consecutive_cycles=max(1, self.t_max),
            cooldown_steps=2,
        )

    def classify_check_probs(
        self,
        settled_p: float,
        clash_p: float,
        undetermined_p: float,
        halt_p: float,
        tick_completed: int,
        osc: ClampedOscillator,
    ) -> Dict[str, Any]:
        """Step the Meta-Valve ClampedOscillator and decide halt/continue + 3-valued Topos signal."""
        # Drive intensity rises when unsettled (1 - settled_p), clamped to [0, 1]
        drive = max(0.0, min(1.0, 1.0 - float(settled_p)))
        osc_rec = osc.step(Fraction(int(round(drive * 1000)), 1000))

        # 3-valued Noetic Topos state
        if clash_p >= self.abstain_threshold and clash_p >= undetermined_p and clash_p >= settled_p:
            topos_state = "CONTRADICTION_CLASH"
        elif undetermined_p >= self.abstain_threshold and undetermined_p >= settled_p:
            topos_state = "MISSING_INFO_UNDETERMINED"
        elif settled_p >= self.settle_threshold:
            topos_state = "SETTLED"
        else:
            topos_state = "UNSETTLED"

        should_halt = False
        halt_reason = "CONTINUE"
        if tick_completed >= self.t_max:
            should_halt = True
            halt_reason = "T_MAX_CEILING"
        elif osc_rec.get("in_cooldown"):
            should_halt = True
            halt_reason = "META_VALVE_OSCILLATOR_CLAMP"
        elif halt_p >= self.halt_threshold and topos_state in (
            "SETTLED",
            "CONTRADICTION_CLASH",
            "MISSING_INFO_UNDETERMINED",
        ):
            should_halt = True
            halt_reason = f"EARLY_HALT_{topos_state}"

        route_refusal = bool(
            should_halt and topos_state in ("CONTRADICTION_CLASH", "MISSING_INFO_UNDETERMINED")
        )
        return {
            "tick_completed": int(tick_completed),
            "topos_state": topos_state,
            "should_halt": should_halt,
            "halt_reason": halt_reason,
            "route_refusal": route_refusal,
            "settled_p": float(settled_p),
            "clash_p": float(clash_p),
            "undetermined_p": float(undetermined_p),
            "halt_p": float(halt_p),
            "oscillator_energy": float(Fraction(str(osc_rec.get("energy", 0)))),
            "oscillator_clamped": bool(osc_rec.get("clamped", False)),
            "oscillator_in_cooldown": bool(osc_rec.get("in_cooldown", False)),
        }


def label_check_target_for_item(item: Dict[str, Any]) -> int:
    """Map an offline training item to its 3-valued Noetic Topos check target index (0, 1, or 2)."""
    if bool(item.get("contradiction", False)) or str(item.get("flip", "")).lower() == "contradiction":
        return CHECK_IDX_CONTRADICTION_CLASH
    if not bool(item.get("weights_present", True)):
        return CHECK_IDX_MISSING_INFO_UNDETERMINED
    return CHECK_IDX_SETTLED


def evaluate_phase4_bars(metrics: Dict[str, Any]) -> Dict[str, Any]:
    """Deterministic, zero-rounding pre-set Phase 4 Bar 4A-4D verifier with honest 2026-08-21 Colour Scale."""
    c1_acc = float(metrics["control1_visible_acc"])
    c2_acc = float(metrics["control2_direct_t0_acc"])
    wm_acc = float(metrics["test_arm_silent_acc"])

    c1_flips = {k: float(v) for k, v in metrics.get("control1_by_flip", {}).items()}
    c2_flips = {k: float(v) for k, v in metrics.get("control2_by_flip", {}).items()}
    wm_flips = {k: float(v) for k, v in metrics.get("test_arm_by_flip", {}).items()}

    delta_vs_c1_pp = (wm_acc - c1_acc) * 100.0
    delta_vs_c2_pp = (wm_acc - c2_acc) * 100.0
    flip_deltas_vs_c1 = {k: (wm_flips.get(k, 0.0) - c1_flips.get(k, 0.0)) * 100.0 for k in c1_flips}
    flip_deltas_vs_c2 = {k: (wm_flips.get(k, 0.0) - c2_flips.get(k, 0.0)) * 100.0 for k in c2_flips}

    bar_4a = bool(
        delta_vs_c1_pp >= -2.0
        and delta_vs_c2_pp >= 10.0
        and all(d >= -2.0 for d in flip_deltas_vs_c1.values())
        and all(d >= 10.0 for d in flip_deltas_vs_c2.values())
    )

    c1_toks = float(metrics["control1_mean_output_tokens"])
    wm_toks = float(metrics["test_arm_mean_output_tokens"])
    tok_cut_pct = ((c1_toks - wm_toks) / c1_toks * 100.0) if c1_toks > 0.0 else 0.0
    c1_ms = float(metrics["control1_wall_ms_per_q"])
    wm_ms = float(metrics["test_arm_wall_ms_per_q"])
    bar_4b = bool(tok_cut_pct >= 50.0 and wm_ms < c1_ms)

    peek_match_rate = float(metrics["peek_matches_silent_rate"])
    ablation_zero_acc = float(metrics["ablation_zero_mwork_acc"])
    ablation_shuffle_acc = float(metrics["ablation_shuffle_mwork_acc"])
    ablation_zero_drop_pp = (wm_acc - ablation_zero_acc) * 100.0
    ablation_shuffle_drop_pp = (wm_acc - ablation_shuffle_acc) * 100.0
    bar_4c = bool(
        peek_match_rate >= 0.90
        and ablation_zero_drop_pp >= 15.0
        and ablation_shuffle_drop_pp >= 15.0
    )

    cross_turn_exact_match = float(metrics["cross_turn_clear_exact_rate"])
    cas200_exact = int(metrics["cas200_exact"])
    prior_skills_licensed = int(metrics["prior_skills_licensed"])
    off_switch_regressions = int(metrics["off_switch_regressions"])
    bar_4d = bool(
        cross_turn_exact_match == 1.0
        and cas200_exact == 200
        and prior_skills_licensed == 5
        and off_switch_regressions == 0
    )

    all_pass = bool(bar_4a and bar_4b and bar_4c and bar_4d)
    if all_pass:
        status_mark, status_word = "✅", "VALIDATED"
    elif bar_4d and (bar_4a or bar_4b or bar_4c):
        status_mark, status_word = "🟨", "GREY"
    else:
        status_mark, status_word = "🟥", "NOT LICENSED"

    return {
        "bar_4a_accuracy_pass": bar_4a,
        "bar_4b_space_speed_pass": bar_4b,
        "bar_4c_glassbox_causality_pass": bar_4c,
        "bar_4d_zero_bleed_zero_forgetting_pass": bar_4d,
        "all_bars_pass": all_pass,
        "status_mark": status_mark,
        "status_word": status_word,
        "delta_vs_control1_pp": delta_vs_c1_pp,
        "delta_vs_control2_pp": delta_vs_c2_pp,
        "flip_deltas_vs_control1_pp": flip_deltas_vs_c1,
        "flip_deltas_vs_control2_pp": flip_deltas_vs_c2,
        "output_token_reduction_pct": tok_cut_pct,
        "latency_delta_ms": wm_ms - c1_ms,
        "peek_matches_silent_rate": peek_match_rate,
        "ablation_zero_drop_pp": ablation_zero_drop_pp,
        "ablation_shuffle_drop_pp": ablation_shuffle_drop_pp,
        "cross_turn_clear_exact_rate": cross_turn_exact_match,
        "cas200_exact": cas200_exact,
        "prior_skills_licensed": prior_skills_licensed,
        "off_switch_regressions": off_switch_regressions,
    }


def build_working_memory_model(base_model: Any, cfg: Optional[WorkingMemoryConfig] = None) -> Any:
    """Lazily construct GPU-side CTTWorkingMemoryModel wrapping frozen CTTModel (ZERO edits to model.py)."""
    import torch
    import torch.nn as nn
    import torch.nn.functional as F
    from helm_cas_translator.model import sinusoid
    from helm_cas_translator.vocab import PAD

    config = cfg or WorkingMemoryConfig(d_model=int(base_model.d))
    config.validate()

    class _ScratchpadBlock(nn.Module):
        """One lightweight shared-weight recurrent block updating 16 M_work slots against read-only mem."""

        def __init__(self, c: WorkingMemoryConfig) -> None:
            super().__init__()
            self.ln_cross_q = nn.LayerNorm(c.d_model)
            self.ln_cross_kv = nn.LayerNorm(c.d_model)
            self.cross_attn = nn.MultiheadAttention(c.d_model, c.heads, dropout=c.dropout, batch_first=True)
            self.ln_self = nn.LayerNorm(c.d_model)
            self.self_attn = nn.MultiheadAttention(c.d_model, c.heads, dropout=c.dropout, batch_first=True)
            self.ln_ffn = nn.LayerNorm(c.d_model)
            self.ffn1 = nn.Linear(c.d_model, c.ff_dim)
            self.ffn2 = nn.Linear(c.ff_dim, c.d_model)
            self.drop = nn.Dropout(c.dropout)

        def forward(
            self,
            m_work: torch.Tensor,
            mem_ro: torch.Tensor,
            src_pad: torch.Tensor,
            bank_scales: torch.Tensor,
        ) -> torch.Tensor:
            q = self.ln_cross_q(m_work)
            kv = self.ln_cross_kv(mem_ro)
            c_out, _ = self.cross_attn(q, kv, kv, key_padding_mask=src_pad, need_weights=False)
            m_work = m_work + bank_scales * self.drop(c_out)

            s_in = self.ln_self(m_work)
            s_out, _ = self.self_attn(s_in, s_in, s_in, need_weights=False)
            m_work = m_work + bank_scales * self.drop(s_out)

            f_in = self.ln_ffn(m_work)
            f_out = self.ffn2(self.drop(F.gelu(self.ffn1(f_in))))
            m_work = m_work + bank_scales * self.drop(f_out)
            return m_work

    class CTTWorkingMemoryModel(nn.Module):
        """External zero-edit wrapper adding 16-slot glass-box working memory between CTTModel.encode and decode_logp."""

        def __init__(self, base: nn.Module, c: WorkingMemoryConfig) -> None:
            super().__init__()
            self.base = base
            self.cfg = c
            self.init_slots = nn.Parameter(torch.randn(c.n_slots, c.d_model) * (c.d_model ** -0.5))
            self.tick_emb = nn.Embedding(c.t_max + 1, c.d_model)
            self.block = _ScratchpadBlock(c)
            self.work_norm = nn.LayerNorm(c.d_model)
            # Zero-init residual gate blending [mem, M_work] cross-attention -> bit-identical at Step 0!
            self.work_gate = nn.Parameter(torch.zeros(1))
            # Per-bank update scales: [anchor (read-mostly), work (mutable), check]
            self.bank_log_scales = nn.Parameter(
                torch.tensor([math.log(c.anchor_update_scale), 0.0, 0.0], dtype=torch.float32)
            )
            check_dim = (SLOTS_CHECK[1] - SLOTS_CHECK[0]) * c.d_model
            self.check_head = nn.Linear(check_dim, 4)
            self.tick_budget = MetaValveTickBudget(
                t_max=c.t_max,
                halt_threshold=c.halt_threshold,
                settle_threshold=c.settle_threshold,
                abstain_threshold=c.abstain_threshold,
            )

        def extra_parameters(self):
            return [p for name, p in self.named_parameters() if not name.startswith("base.")]

        def n_extra_parameters(self) -> int:
            return sum(p.numel() for p in self.extra_parameters())

        def _slot_bank_scales(self, device: torch.device, dtype: torch.dtype) -> torch.Tensor:
            vals = torch.sigmoid(self.bank_log_scales).to(device=device, dtype=dtype)
            out = torch.empty((1, SLOTS_TOTAL, 1), device=device, dtype=dtype)
            out[:, SLOTS_ANCHOR[0]:SLOTS_ANCHOR[1], :] = vals[0]
            out[:, SLOTS_WORK[0]:SLOTS_WORK[1], :] = vals[1]
            out[:, SLOTS_CHECK[0]:SLOTS_CHECK[1], :] = vals[2]
            return out

        def encode_readonly(self, src: torch.Tensor) -> Tuple[torch.Tensor, torch.Tensor]:
            return self.base.encode(src)

        def think(
            self,
            mem: torch.Tensor,
            src_pad: torch.Tensor,
            *,
            max_ticks: Optional[int] = None,
            adaptive_halt: bool = True,
            ablate_work: str = "none",
            ablation_seed: int = 20261201,
        ) -> Tuple[torch.Tensor, Dict[str, Any]]:
            """Fresh CLEAR per query -> run T <= T_max recurrent ticks against strictly read-only mem."""
            bsz = mem.size(0)
            t_cap = self.cfg.t_max if max_ticks is None else max(0, min(int(max_ticks), self.cfg.t_max))
            # Fresh CLEAR per query: zero state carried across turns!
            m_work = self.init_slots.unsqueeze(0).expand(bsz, -1, -1).clone()
            bank_scales = self._slot_bank_scales(mem.device, m_work.dtype)

            # Meta-Valve ClampedOscillator (fresh per query, tracks batch mean halt/check when adaptive_halt)
            osc = self.tick_budget.new_oscillator()
            ticks_used = 0
            last_valve: Dict[str, Any] = {
                "tick_completed": 0,
                "topos_state": "UNSETTLED",
                "should_halt": t_cap == 0,
                "halt_reason": "T_ZERO" if t_cap == 0 else "RUNNING",
                "route_refusal": False,
            }

            for t in range(t_cap):
                t_idx = torch.full((1,), t, device=mem.device, dtype=torch.long)
                m_work = m_work + self.tick_emb(t_idx).unsqueeze(0)
                m_work = self.block(m_work, mem, src_pad, bank_scales)
                ticks_used = t + 1
                if adaptive_halt and not self.training:
                    m_chk = self.work_norm(m_work)[:, SLOTS_CHECK[0]:SLOTS_CHECK[1], :].reshape(bsz, -1)
                    chk_logits = self.check_head(m_chk)
                    chk_p = torch.sigmoid(chk_logits).mean(dim=0).detach().cpu().tolist()
                    last_valve = self.tick_budget.classify_check_probs(
                        chk_p[CHECK_IDX_SETTLED],
                        chk_p[CHECK_IDX_CONTRADICTION_CLASH],
                        chk_p[CHECK_IDX_MISSING_INFO_UNDETERMINED],
                        chk_p[CHECK_IDX_HALT],
                        ticks_used,
                        osc,
                    )
                    if last_valve["should_halt"]:
                        break

            m_work = self.work_norm(m_work)
            m_chk_final = m_work[:, SLOTS_CHECK[0]:SLOTS_CHECK[1], :].reshape(bsz, -1)
            check_logits = self.check_head(m_chk_final)

            # Optional Bar 4C(ii) Causal Ablation (strictly on M_work while keeping mem 100% intact)
            if ablate_work == "zero":
                m_work = torch.zeros_like(m_work)
            elif ablate_work == "shuffle":
                g = torch.Generator(device=m_work.device)
                g.manual_seed(int(ablation_seed))
                perm = torch.randperm(m_work.size(1), generator=g, device=m_work.device)
                m_work = m_work[:, perm, :]
            elif ablate_work != "none":
                raise ValueError(f"Unknown ablate_work={ablate_work!r}")

            info = {
                "ticks_used": ticks_used,
                "check_logits": check_logits,
                "valve": last_valve,
                "ablate_work": ablate_work,
            }
            return m_work, info

        def _single_pass_gated_cross_attn(
            self,
            layer: nn.Module,
            q_in: torch.Tensor,
            mem: torch.Tensor,
            m_work: torch.Tensor,
            src_pad: torch.Tensor,
            gate_scalar: torch.Tensor,
        ) -> torch.Tensor:
            """Single-pass exact `[mem, M_work]` cross-attention with zero-init residual gate."""
            mha = layer.multihead_attn
            bsz, lt, d = q_in.shape
            ls = mem.size(1)
            lw = m_work.size(1)
            n_heads = mha.num_heads
            head_dim = d // n_heads

            mem_full = torch.cat([mem, m_work], dim=1)
            w_q, w_k, w_v = mha.in_proj_weight.chunk(3, dim=0)
            b_q, b_k, b_v = mha.in_proj_bias.chunk(3, dim=0)

            q = F.linear(q_in, w_q, b_q).view(bsz, lt, n_heads, head_dim).transpose(1, 2)
            k = F.linear(mem_full, w_k, b_k).view(bsz, ls + lw, n_heads, head_dim).transpose(1, 2)
            v = F.linear(mem_full, w_v, b_v).view(bsz, ls + lw, n_heads, head_dim).transpose(1, 2)

            scores_full = torch.matmul(q, k.transpose(-2, -1)) * (head_dim ** -0.5)
            work_pad = torch.zeros((bsz, lw), dtype=torch.bool, device=src_pad.device)
            pad_full = torch.cat([src_pad, work_pad], dim=1)
            scores_full = scores_full.masked_fill(pad_full[:, None, None, :], float("-inf"))

            # Exact mem-only context (reuses already-computed scores_full[..., :ls] & v[..., :ls, :])
            scores_mem = scores_full[..., :ls]
            attn_mem = F.softmax(scores_mem, dim=-1)
            attn_full = F.softmax(scores_full, dim=-1)
            if self.training and mha.dropout > 0.0:
                attn_mem = F.dropout(attn_mem, p=mha.dropout, training=True)
                attn_full = F.dropout(attn_full, p=mha.dropout, training=True)

            ctx_mem = torch.matmul(attn_mem, v[:, :, :ls, :])
            ctx_full = torch.matmul(attn_full, v)
            ctx = ctx_mem + gate_scalar * (ctx_full - ctx_mem)
            ctx = ctx.transpose(1, 2).contiguous().view(bsz, lt, d)
            return F.linear(ctx, mha.out_proj.weight, mha.out_proj.bias)

        def decode_logp_with_memory(
            self,
            src: torch.Tensor,
            mem: torch.Tensor,
            src_pad: torch.Tensor,
            tgt_in: torch.Tensor,
            m_work: Optional[torch.Tensor],
            *,
            force_base_only: bool = False,
        ) -> torch.Tensor:
            """Decode next-token logp using `[mem, M_work]` cross-attention while keeping copy head strictly on `mem`."""
            gate_val = torch.tanh(self.work_gate)
            if (
                force_base_only
                or m_work is None
                or (not self.training and float(gate_val.detach().abs().max().item()) == 0.0)
            ):
                return self.base.decode_logp(src, mem, src_pad, tgt_in)

            lt = tgt_in.size(1)
            y = self.base.emb(tgt_in) * math.sqrt(self.base.d) + sinusoid(lt, self.base.d, tgt_in.device)
            causal = torch.triu(torch.ones(lt, lt, device=tgt_in.device, dtype=torch.bool), diagonal=1)
            tgt_pad = tgt_in.eq(PAD)

            x = y
            for layer in self.base.decoder.layers:
                # 1. Self-attention (Pre-LN matching CTTModel norm_first=True)
                sa_in = layer.norm1(x)
                sa_out, _ = layer.self_attn(
                    sa_in, sa_in, sa_in, attn_mask=causal, key_padding_mask=tgt_pad, need_weights=False
                )
                x = x + layer.dropout1(sa_out)
                # 2. Single-pass zero-init residual cross-attention over [mem, M_work]
                ca_in = layer.norm2(x)
                ca_out = self._single_pass_gated_cross_attn(layer, ca_in, mem, m_work, src_pad, gate_val)
                x = x + layer.dropout2(ca_out)
                # 3. FFN (Pre-LN)
                ff_in = layer.norm3(x)
                ff_out = layer.linear2(layer.dropout(layer.activation(layer.linear1(ff_in))))
                x = x + layer.dropout3(ff_out)

            h = self.base.decoder.norm(x) if self.base.decoder.norm is not None else x
            logits = h @ self.base.emb.weight.t() + self.base.out_bias
            p_vocab = F.softmax(logits, dim=-1)

            # Copy / pointer head strictly masked to real input token positions 0..len(src)-1 (mem ONLY!)
            scores = torch.bmm(self.base.copy_w(h), mem.transpose(1, 2)) / math.sqrt(self.base.d)
            scores = scores.masked_fill(src_pad.unsqueeze(1), float("-inf"))
            attn = F.softmax(scores, dim=-1)
            ctx = torch.bmm(attn, mem)
            g = torch.sigmoid(self.base.gate(torch.cat([h, ctx], dim=-1)))
            p_copy = torch.zeros_like(p_vocab).scatter_add_(2, src.unsqueeze(1).expand(-1, lt, -1), attn)
            p = (1.0 - g) * p_vocab + g * p_copy
            return torch.log(p.clamp_min(1e-12))

        @torch.no_grad()
        def greedy_decode_from_memory(
            self,
            src: torch.Tensor,
            mem: torch.Tensor,
            src_pad: torch.Tensor,
            m_work: Optional[torch.Tensor],
            prefix_ids: Sequence[int],
            *,
            eos_id: int,
            max_new_tokens: int = 192,
            force_base_only: bool = False,
        ) -> List[List[int]]:
            """Greedy decode starting from existing-vocab decoder prefix (`[BOS, |E]` Silent or `[BOS, |A]` Peek)."""
            bsz = src.size(0)
            ys = torch.tensor([list(prefix_ids)] * bsz, dtype=torch.long, device=src.device)
            done = [False] * bsz
            for _ in range(int(max_new_tokens)):
                logp = self.decode_logp_with_memory(
                    src, mem, src_pad, ys, m_work, force_base_only=force_base_only
                )
                nxt = logp[:, -1, :].argmax(dim=-1)
                ys = torch.cat([ys, nxt.unsqueeze(1)], dim=1)
                for i in range(bsz):
                    if int(nxt[i].item()) == int(eos_id):
                        done[i] = True
                if all(done):
                    break
            out: List[List[int]] = []
            plen = len(prefix_ids)
            for i in range(bsz):
                seq = ys[i].tolist()[plen:]
                if eos_id in seq:
                    seq = seq[: seq.index(eos_id)]
                out.append(seq)
            return out

    return CTTWorkingMemoryModel(base_model, config)
