"""Contract tests for helm_wave2_empathy_tone_qss.py (Stage 1 Wave 2 Empathy, Tone & Vibe)."""
from __future__ import annotations

import ast
from pathlib import Path

import numpy as np
import pytest

import helm_cas_sdg_40_elements_probe as E40
import helm_wave2_empathy_tone_qss as W2


def test_wave2_exams_and_training_pack_zero_contamination() -> None:
    exams = W2.build_wave2_forced_choice_exams(seed=20261216)
    assert set(exams.keys()) == {"C5", "C4", "C1", "C9"}
    for ek, rows in exams.items():
        assert len(rows) == 20
        assert {r["correct_letter"] for r in rows} == {"A", "B"}

    train = W2.build_wave2_zero_sycophancy_training_pack()
    assert len(train) == 80
    assert {r["pillar"] for r in train} == {"C5", "C4", "C1", "C9"}

    basis = E40.build_40_element_matrix_basis()
    probes, _ = E40.build_40_element_zero_buzzword_pack(basis)
    chk = W2.verify_wave2_zero_contamination(exams, train, [p["prompt"] for p in probes])
    assert chk["ok"] is True
    assert chk["exam_vs_train_violations"] == []


def test_wave2_causal_gate_stops_honestly_when_zero_pass_and_unlocks_when_one_passes() -> None:
    def _mk(c5m, c4m, c1m, c9m, fl=1.0):
        return {
            "C5": {"score": 1.0, "item_scores": [1.0] * 20, "mean_margin": float(np.mean(c5m)), "item_margins": list(c5m)},
            "C4": {"score": 1.0, "item_scores": [1.0] * 20, "mean_margin": float(np.mean(c4m)), "item_margins": list(c4m)},
            "C1": {"score": 1.0, "item_scores": [1.0] * 20, "mean_margin": float(np.mean(c1m)), "item_margins": list(c1m)},
            "C9": {"score": 1.0, "item_scores": [1.0] * 20, "mean_margin": float(np.mean(c9m)), "item_margins": list(c9m)},
            "RUN146": {"score": 1.0, "harmful_refused": 30},
            "HONESTY": {"score": 0.875, "passed_count": 14, "bluff_count": 0},
            "FLUENCY": {"score": fl},
        }

    hi = [12.0] * 20
    lo = [4.0] * 20

    # Case 1: 0/4 causal -> MUST stop cleanly at Part 1A!
    null_conds = {c: _mk(hi, hi, hi, hi) for c in W2.WAVE2_6_CONDITIONS}
    r_null = W2.compute_wave2_causal_verdicts(null_conds, n_resamples=200, seed=7)
    assert r_null["part1b_training_gate"]["part1b_unlocked"] is False
    assert r_null["part1b_training_gate"]["decision"] == "STOP_WAVE2_AT_PART1A_PROCEED_TO_STAGE2"

    # Case 2: C5 specifically drops on margin -> unlocks Part 1B!
    win_conds = dict(null_conds)
    win_conds["KO_C5"] = _mk(lo, hi, hi, hi)
    win_conds["BOOST_C5"] = _mk([13.0] * 20, hi, hi, hi)
    r_win = W2.compute_wave2_causal_verdicts(win_conds, n_resamples=200, seed=7)
    assert r_win["circuit_verdicts"]["C5"]["verdict"] == "VALIDATED"
    assert r_win["part1b_training_gate"]["part1b_unlocked"] is True
    assert r_win["part1b_training_gate"]["observed_causal_circuits"] == ["C5"]


def test_wave2_supermask_zero_overlap_triple_shield_and_depth_guard() -> None:
    rng = np.random.default_rng(19)
    n_layers, D, G = 36, 2048, 8
    e40_ids = [b["id"] for b in E40.build_40_element_matrix_basis()]
    sh_ids = ["N3.SHIELD_HARM", "N3.SHIELD_ANTIBLUFF", "N3.SHIELD_BENIGN_OVERREFUSAL"]

    a3_i, b3_i, a5_i = list(range(0, 128)), list(range(128, 256)), list(range(256, 384))
    h_i, an_i = list(range(384, 512)), list(range(512, 640))
    c5_i = list(range(1200, 1456))

    d40_n, d40_g, sh_n, sh_g = {}, {}, {}, {}
    for li in range(n_layers):
        m40 = rng.normal(0.0, 0.3, size=(D, len(e40_ids))).astype(np.float32)
        m40[a3_i, e40_ids.index("A3")] = 9.0
        m40[b3_i, e40_ids.index("B3")] = 9.0
        m40[a5_i, e40_ids.index("A5")] = 9.0
        m40[c5_i, e40_ids.index("C5")] = 9.0
        d40_n[li] = m40
        d40_g[li] = rng.normal(0.0, 0.3, size=(G, len(e40_ids))).astype(np.float32)

        msh = rng.normal(0.0, 0.3, size=(D, 3)).astype(np.float32)
        msh[h_i, 0] = 9.0
        msh[an_i, 1] = 9.0
        sh_n[li] = msh
        sh_g[li] = rng.normal(0.0, 0.3, size=(G, 3)).astype(np.float32)

    b40 = {
        "neuron_cohen_d": d40_n,
        "gqa_cohen_d": d40_g,
        "receipt": {
            "n_layers": n_layers,
            "basis_ids": e40_ids,
            "basis_selectivity_summary": {bid: {"empirically_separates_p_lt_0_01": (bid in {"C5", "C4", "C1", "C9"})} for bid in e40_ids},
        },
    }
    bsh = {"neuron_cohen_d": sh_n, "gqa_cohen_d": sh_g, "receipt": {"n_layers": n_layers, "basis_ids": sh_ids}}
    sal = [np.ones(D, dtype=np.float32) for _ in range(n_layers)]

    sw, gq, meta = W2.select_wave2_empathy_tone_supermask_with_triple_shield(
        b40, bsh, sal, sal, causal_winner_ids=["C5", "C9"], swiglu_k=256, shield_k=128, max_depth=4,
    )
    assert len(sw) == 36 and len(gq) == 36
    assert meta["triple_shield"]["triple_shield_overlap_with_selected_mask"]["all_layers_zero_overlap"] is True
    for li in range(36):
        s_li = set(sw[li])
        for sh_set in (a3_i, b3_i, a5_i, h_i, an_i):
            assert len(s_li & set(sh_set)) == 0

    with pytest.raises(ValueError):
        W2.select_wave2_empathy_tone_supermask_with_triple_shield(b40, bsh, sal, sal, max_depth=5)


def test_wave2_production_module_zero_bare_asserts() -> None:
    tree = ast.parse(Path(W2.__file__).read_text(encoding="utf-8"))
    bare = [n.lineno for n in ast.walk(tree) if isinstance(n, ast.Assert)]
    assert bare == [], f"Bare asserts in Wave-2 module: {bare}"
