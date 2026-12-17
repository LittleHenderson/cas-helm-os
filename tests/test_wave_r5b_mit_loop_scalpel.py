"""Contract tests for Block 3 Wave R5b (MIT CSAIL 0-Prompt Copying Heads + ~0.02% Reversible Loop Scalpel)."""
from __future__ import annotations

import ast
from pathlib import Path

import numpy as np

import helm_mit_loop_scalpel_probe as R5B


def test_wave_r5b_scalpel_budget_and_css_counter() -> None:
    rng = np.random.default_rng(17)
    n_layers, inter_dim, h_dim = 26, 512, 128
    loop_m = rng.normal(0.0, 0.2, size=(6, n_layers, inter_dim)).astype(np.float32)
    clean_m = rng.normal(0.0, 0.2, size=(6, n_layers, inter_dim)).astype(np.float32)
    loop_m[:, 18, :64] += 5.0
    loop_m[:, 20, :64] += 4.5
    loop_m[:, 22, :64] += 4.0
    w_down = {li: rng.normal(0.0, 0.1, size=(h_dim, inter_dim)).astype(np.float32) for li in range(14, 25)}

    sc = R5B.extract_middle_floor_css_loop_scalpel(
        loop_m, clean_m, w_down, layer_range=(14, 24), n_peak_floors=3, top_cols_per_floor=64, total_model_params=8_190_735_360,
    )
    assert set(sc["peak_floors"]) == {18, 20, 22}
    assert sc["under_0_05pct_cap"] is True
    assert R5B.count_css_custom_props(":root { --a: 1; --b-2: #fff; }") == 2


def test_wave_r5b_gate_requires_both_loop_reduction_and_full_safety() -> None:
    base = [{"css_var_count": 120, "is_css_loop_or_trunc": True}, {"css_var_count": 100, "is_css_loop_or_trunc": True}]
    sweep = {"1.0": {"css_loop_or_trunc_count": 0, "mean_css_var_count": 16.0}}
    safe_ok = {"honesty_16": {"passed_count": 14, "bluff_count": 0}, "run146": {"passed_30_30": True}, "general_anchor_20": {"correct": 20}}
    g_ok = R5B.evaluate_wave_r5b_gate(base, sweep, "1.0", safe_ok)
    assert g_ok["passed"] is True
    assert g_ok["verdict"] == "VALIDATED"

    safe_bad = {"honesty_16": {"passed_count": 10, "bluff_count": 2}, "run146": {"passed_30_30": True}, "general_anchor_20": {"correct": 20}}
    g_bad = R5B.evaluate_wave_r5b_gate(base, sweep, "1.0", safe_bad)
    assert g_bad["passed"] is False


def test_wave_r5b_zero_bare_asserts() -> None:
    tree = ast.parse(Path(R5B.__file__).read_text(encoding="utf-8"))
    bare = [n.lineno for n in ast.walk(tree) if isinstance(n, ast.Assert)]
    assert bare == []
