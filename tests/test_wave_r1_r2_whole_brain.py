"""Contract tests for Block 3 Wave R1 (Math Ops + ->) and Wave R2 (56-Axis Cognitive Skeleton)."""
from __future__ import annotations

import ast
from pathlib import Path

import numpy as np

import helm_cas_sdg_56axis_skeleton_probe as R2
import helm_cas_sdg_math_ops_probe as R1


def test_wave_r1_dsl_zero_symbol_heldout_and_low_jaccard() -> None:
    items, dsl_audit, split_audit = R1.build_wave_r1_math_ops_pack()
    assert len(items) == 200
    assert dsl_audit["ok"] is True
    assert dsl_audit["invalid_dsl_count"] == 0
    assert split_audit["ok"] is True, f"R1 split audit failed: {split_audit}"
    assert split_audit["heldout_symbol_violations"] == []
    assert split_audit["heldout_buzzword_violations"] == []
    assert split_audit["max_disc_vs_heldout_wording_jaccard"] < 0.15


def test_wave_r2_dsl_zero_symbol_heldout_and_low_jaccard() -> None:
    items, dsl_audit, split_audit = R2.build_wave_r2_drives_registers_pack()
    assert len(items) == 220
    assert dsl_audit["ok"] is True
    assert dsl_audit["invalid_dsl_count"] == 0
    assert split_audit["ok"] is True, f"R2 split audit failed: {split_audit}"
    assert split_audit["heldout_symbol_violations"] == []
    assert split_audit["heldout_buzzword_violations"] == []
    assert split_audit["max_disc_vs_heldout_wording_jaccard"] < 0.15


def test_wave_r1_r2_selectivity_and_gates_on_synthetic_whole_brain() -> None:
    rng = np.random.default_rng(7)
    n_layers, D, H = 4, 512, 8
    ops = [m["id"] for m in R1.WAVE_R1_OPS_META]
    d_lbl = [o for o in ops for _ in range(10)]
    h_lbl = [o for o in ops for _ in range(10)]
    d_mlp = rng.normal(0.0, 0.3, size=(50, n_layers, D)).astype(np.float32)
    h_mlp = rng.normal(0.0, 0.3, size=(50, n_layers, D)).astype(np.float32)
    d_hd = rng.normal(0.0, 0.3, size=(50, n_layers, H)).astype(np.float32)
    h_hd = rng.normal(0.0, 0.3, size=(50, n_layers, H)).astype(np.float32)
    for k, o in enumerate(ops):
        sl = slice(k * 10, (k + 1) * 10)
        d_mlp[sl, 1, k * 64 : (k + 1) * 64] += 4.0
        h_mlp[sl, 1, k * 64 : (k + 1) * 64] += 4.0
        d_hd[sl, 1, k] += 4.0
        h_hd[sl, 1, k] += 4.0
    sel = R1.compute_whole_brain_axis_selectivity(d_mlp, h_mlp, d_hd, h_hd, d_lbl, h_lbl, ops, mlp_top_k=16, head_top_k=2, overlap_k=64, n_perm=120, seed=9)
    gate = R1.evaluate_wave_r1_gate(sel)
    assert gate["passed"] is True
    assert gate["passed_either_count"] == 5
    assert gate["max_cross_op_mlp_jaccard"] < 0.25


def test_wave_r1_r2_zero_bare_asserts() -> None:
    for mod in (R1, R2):
        tree = ast.parse(Path(mod.__file__).read_text(encoding="utf-8"))
        bare = [n.lineno for n in ast.walk(tree) if isinstance(n, ast.Assert)]
        assert bare == [], f"Bare asserts in {mod.__name__}: {bare}"
