"""Contract tests for Block 3 Wave R3 (Fractal Element & Meta-Logic Pilot) and Wave R4 (Compositional Recipes)."""
from __future__ import annotations

import ast
from pathlib import Path

import numpy as np

import helm_cas_sdg_compositional_recipe_test as R4
import helm_cas_sdg_fractal_metalogic_pilot as R3


def test_wave_r3_dsl_zero_symbol_heldout_and_low_jaccard() -> None:
    packs, dsl_audit, split_audit = R3.build_wave_r3_fractal_metalogic_pack()
    assert dsl_audit["ok"] is True
    assert dsl_audit["invalid_dsl_count"] == 0
    assert len(packs["partition_c6"]) == 100
    assert len(packs["partition_d3"]) == 100
    assert len(packs["state_cluster_exclusion"]) == 80
    assert len(packs["relation_cluster_pipeline"]) == 80
    assert len(packs["product_c6_d3"]) == 40
    assert split_audit["ok"] is True, f"R3 split audit failed: {split_audit}"


def test_wave_r4_dsl_zero_symbol_and_synthetic_prediction_knockout() -> None:
    scenarios, exams, dsl_audit, purity = R4.build_wave_r4_compositional_recipe_pack(seed=20261216)
    assert len(scenarios) == 100
    assert len(exams) == 20
    assert dsl_audit["ok"] is True
    assert dsl_audit["invalid_dsl_count"] == 0
    assert purity["ok"] is True, f"R4 purity failed: {purity}"

    # Synthetic compositional test: linear sum of basis vectors must pass p < 0.01!
    rng = np.random.default_rng(13)
    D_m, D_h = 256, 32
    basis_m = {k: rng.normal(0.0, 1.0, size=(D_m,)).astype(np.float32) for k in ("C6", "D3", "C5", "C4", "C1")}
    basis_h = {k: rng.normal(0.0, 1.0, size=(D_h,)).astype(np.float32) for k in ("C6", "D3", "C5", "C4", "C1")}
    obs_m = np.stack([sum(basis_m[g] for g in s["ingredients"]) + rng.normal(0.0, 0.2, size=(D_m,)) for s in scenarios], axis=0).reshape(100, 1, D_m)
    obs_h = np.stack([sum(basis_h[g] for g in s["ingredients"]) + rng.normal(0.0, 0.2, size=(D_h,)) for s in scenarios], axis=0).reshape(100, 1, D_h)
    pred = R4.evaluate_zero_shot_compositional_prediction(obs_m, obs_h, scenarios, basis_m, basis_h, top_k=32, n_perm=200, seed=5)
    assert pred["part4a_passed"] is True
    assert pred["mlp_442368_prediction"]["mean_cosine"] > 0.8

    ko = R4.evaluate_wave_r4_bottleneck_knockout([15.0] * 20, [5.0] * 20, [13.0] * 20, [13.5] * 20, 0.95, n_resamples=200, seed=5)
    assert ko["part4b_passed"] is True
    assert ko["verdict"] == "VALIDATED"


def test_wave_r3_r4_zero_bare_asserts() -> None:
    for mod in (R3, R4):
        tree = ast.parse(Path(mod.__file__).read_text(encoding="utf-8"))
        bare = [n.lineno for n in ast.walk(tree) if isinstance(n, ast.Assert)]
        assert bare == [], f"Bare asserts in {mod.__name__}: {bare}"
