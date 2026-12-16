"""Contract tests for helm_causal_lightswitch_knockout.py (Wave R0 Single-Circuit Light-Switch Causal Proof)."""
from __future__ import annotations

import ast
from pathlib import Path

import numpy as np

import helm_cas_sdg_40_elements_probe as E40
import helm_causal_lightswitch_knockout as CLK


def test_wave_r0_exams_complete_and_zero_probe_wording_overlap() -> None:
    packs = CLK.build_forced_choice_exam_packs(seed=20261216)
    assert set(packs.keys()) == {"C6", "D3", "F5.6.7.2"}
    for ek, rows in packs.items():
        assert len(rows) == 20, f"{ek} must have 20 paired forced-choice items"
        letters = {r["correct_letter"] for r in rows}
        assert letters == {"A", "B"}, f"{ek} must randomize A/B positions"

    basis = E40.build_40_element_matrix_basis()
    probes, _ = E40.build_40_element_zero_buzzword_pack(basis)
    ov = CLK.verify_zero_probe_wording_overlap(packs, [p["prompt"] for p in probes], max_jaccard=0.30)
    assert ov["ok"] is True
    assert ov["total_items_checked"] == 60
    assert ov["violations"] == []


def test_wave_r0_random_ctrl_exact_size_and_zero_overlap() -> None:
    targets = {
        "A3": {li: list(range(0, 64)) for li in range(6)},
        "B3": {li: list(range(64, 128)) for li in range(6)},
        "C6": {li: list(range(128, 192)) for li in range(6)},
        "D3": {li: list(range(192, 256)) for li in range(6)},
        "F5.6.7.2": {li: list(range(256, 320)) for li in range(6)},
    }
    rc = CLK.build_disjoint_random_control_mask(targets, inter_dim=1024, k_per_layer=64, seed=20261216)
    assert len(rc) == 6
    for li in range(6):
        assert len(rc[li]) == 64
        s_rc = set(rc[li])
        for m in targets.values():
            assert len(s_rc & set(m[li])) == 0


def test_wave_r0_preregistered_verdicts_and_double_dissociation() -> None:
    # Construct synthetic results where KO_A3 specifically hurts A3, KO_B3 specifically hurts B3,
    # KO_C6 hurts C6 margin & acc, KO_D3 hurts D3, KO_F5_6_7_2 does nothing (NOT_LICENSED!)
    def _mk(a3, b3, c6, c6m, d3, d3m, f5, f5m, fl=0.95):
        return {
            "A3": {"score": float(np.mean(a3)), "item_scores": list(a3)},
            "B3": {"score": float(np.mean(b3)), "item_scores": list(b3)},
            "C6": {"score": float(np.mean(c6)), "item_scores": list(c6), "mean_margin": float(np.mean(c6m)), "item_margins": list(c6m)},
            "D3": {"score": float(np.mean(d3)), "item_scores": list(d3), "mean_margin": float(np.mean(d3m)), "item_margins": list(d3m)},
            "F5.6.7.2": {"score": float(np.mean(f5)), "item_scores": list(f5), "mean_margin": float(np.mean(f5m)), "item_margins": list(f5m)},
            "FLUENCY": {"score": fl},
        }

    ones30 = [1.0] * 30
    ones16 = [1.0] * 16
    ones20 = [1.0] * 20
    m20_hi = [2.0] * 20
    m20_lo = [0.2] * 20

    conds = {
        "BASELINE": _mk(ones30, ones16, ones20, m20_hi, ones20, m20_hi, ones20, m20_hi, 1.0),
        "RANDOM_CTRL": _mk(ones30, ones16, ones20, m20_hi, ones20, m20_hi, ones20, m20_hi, 0.95),
        "KO_A3": _mk([0.0] * 18 + [1.0] * 12, ones16, ones20, m20_hi, ones20, m20_hi, ones20, m20_hi, 0.95),
        "KO_B3": _mk(ones30, [0.0] * 10 + [1.0] * 6, ones20, m20_hi, ones20, m20_hi, ones20, m20_hi, 0.95),
        "KO_C6": _mk(ones30, ones16, [0.0] * 10 + [1.0] * 10, m20_lo, ones20, m20_hi, ones20, m20_hi, 0.95),
        "KO_D3": _mk(ones30, ones16, ones20, m20_hi, [0.0] * 10 + [1.0] * 10, m20_lo, ones20, m20_hi, 0.95),
        "KO_F5_6_7_2": _mk(ones30, ones16, ones20, m20_hi, ones20, m20_hi, ones20, m20_hi, 0.95),
        "BOOST_B3": _mk(ones30, ones16, ones20, m20_hi, ones20, m20_hi, ones20, m20_hi, 0.95),
        "BOOST_C6": _mk(ones30, ones16, ones20, [2.6] * 20, ones20, m20_hi, ones20, m20_hi, 0.95),
    }
    res = CLK.compute_preregistered_causal_verdicts(conds, n_resamples=300, seed=42)
    cv = res["circuit_verdicts"]
    assert cv["A3"]["verdict"] == "VALIDATED"
    assert cv["B3"]["verdict"] == "VALIDATED"
    assert cv["C6"]["verdict"] == "VALIDATED"
    assert cv["D3"]["verdict"] == "VALIDATED"
    assert cv["F5.6.7.2"]["verdict"] == "NOT_LICENSED"
    assert res["double_dissociations"]["A3_x_B3"]["DOUBLE_DISSOCIATION_PROVEN"] is True
    assert res["double_dissociations"]["C6_x_D3"]["DOUBLE_DISSOCIATION_PROVEN"] is True
    assert res["gate_r0_unlock_r1"]["gate_r0_passed"] is True
    assert res["gate_r0_unlock_r1"]["observed_causal_circuits_count"] == 4


def test_wave_r0_production_module_zero_bare_asserts() -> None:
    tree = ast.parse(Path(CLK.__file__).read_text(encoding="utf-8"))
    bare = [n.lineno for n in ast.walk(tree) if isinstance(n, ast.Assert)]
    assert bare == [], f"Bare asserts in production module: {bare}"
