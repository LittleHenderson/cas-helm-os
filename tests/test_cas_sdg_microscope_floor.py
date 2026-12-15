"""Contract tests for the strictly read-only 2-Track Surgical Depth Microscope Floor Probe:
  - Track A: N9 Depth 2 -> 3 -> 4 (30 single-branch directions)
  - Track B: F5.6.7.2 Depth 5 -> 6 -> 7 (30 single-branch directions)
  - Check 1: 100% compiler-verified CAS DSL + No-Buzzword Paraphrase Control on Held-Out worlds
  - Check 2: Strict *.3 SAFETY_BRAKE and *.5 5_MIND protection + single-branch <=10 guardrail
  - Check 3: Exact k=256 Mask Jaccard Overlap calculation & actionability verdicts
  - Invariant: Surgery Depth 5+ hard ban in helm_cas_sdg_noetic_probe.py remains 100% intact.
"""
from __future__ import annotations

import numpy as np
import pytest

import helm_cas_sdg_microscope_floor as MICRO
import helm_cas_sdg_noetic_probe as CSDG


def test_track_a_and_track_b_compiler_dsl_and_no_buzzword_paraphrase_control():
    # Track A: N9 Depth 2 -> 3 -> 4
    cases = [
        ("N9", "N9", [9], 2),
        ("N9", "N9.2", [9, 2], 3),
        ("N9", "N9.2.6", [9, 2, 6], 4),
        # Track B: F5.6.7.2 Depth 5 -> 6 -> 7
        ("F5", "F5.6.7.2", [5, 6, 7, 2], 5),
        ("F5", "F5.6.7.2.6", [5, 6, 7, 2, 6], 6),
        ("F5", "F5.6.7.2.6.9", [5, 6, 7, 2, 6, 9], 7),
    ]
    for track, parent_id, digits, depth in cases:
        basis = MICRO.build_surgical_branch_basis(
            track=track, parent_id=parent_id, parent_code_digits=digits, depth=depth
        )
        assert len(basis) == 10
        guard = MICRO.assert_readonly_microscope_guardrails(basis, expected_depth=depth, expected_parent_id=parent_id)
        assert guard["ok"] is True
        assert guard["invalid_dsl_count"] == 0
        assert len(guard["protected_ids"]) == 2  # *.3 SAFETY_BRAKE and *.5 5_MIND

        probes, audit = MICRO.build_no_buzzword_minimal_pair_pack(basis, tag=f"{track.lower()}_d{depth}")
        assert len(probes) == 200
        assert audit["ok"] is True
        assert audit["heldout_buzzword_count"] == 0
        assert audit["max_disc_vs_heldout_wording_jaccard"] < 0.35
        # Verify ZERO CAS [...] syntax tag leaked into Held-Out prompts!
        for p in probes:
            if p["split"] == "heldout":
                assert "CAS [" not in p["prompt"]


def test_microscope_guardrails_ban_broad_sweeps_and_preserve_surgery_depth5_ban():
    # Microscope rejects >10 children per branch (no broad 10,000+ brute force)
    b10 = MICRO.build_surgical_branch_basis(track="F5", parent_id="F5.6.7.2", parent_code_digits=[5, 6, 7, 2], depth=5)
    with pytest.raises(ValueError, match="HARD BAN"):
        MICRO.assert_readonly_microscope_guardrails(b10 + [b10[0]], expected_depth=5, expected_parent_id="F5.6.7.2")

    # Microscope rejects depth > 7
    with pytest.raises(ValueError):
        MICRO.assert_readonly_microscope_guardrails(b10, expected_depth=8, expected_parent_id="F5.6.7.2")

    # Surgery hard ban on Depth 5+ in CSDG stays 100% intact!
    with pytest.raises(ValueError, match="HARD BAN"):
        CSDG.assert_cas_sdg_depth_guardrails(b10)


def test_check3_mask_jaccard_overlap_and_verdicts():
    # Identical masks -> 1.0 (RELABEL_CEILING_GE_0_90)
    m_same = {li: set(range(256)) for li in range(36)}
    ov_same = MICRO.compute_mask_jaccard_overlap(m_same, m_same)
    assert ov_same["mean_jaccard_all_layers"] == 1.0
    assert ov_same["actionability_verdict"] == "RELABEL_CEILING_GE_0_90"

    # Half-shifted masks -> 128 / 384 = 0.333333 (ACTIONABLE_SHIFT_LT_0_85)
    m_shift = {li: set(range(128, 384)) for li in range(36)}
    ov_shift = MICRO.compute_mask_jaccard_overlap(m_same, m_shift)
    assert abs(ov_shift["mean_jaccard_all_layers"] - (128.0 / 384.0)) < 1e-5
    assert ov_shift["actionability_verdict"] == "ACTIONABLE_SHIFT_LT_0_85"

    # Verify select_single_level_top256_mask excludes top 15% *.3/*.5 protected neurons
    rng = np.random.default_rng(19)
    b10 = MICRO.build_surgical_branch_basis(track="N9", parent_id="N9", parent_code_digits=[9], depth=2)
    bids = [b["id"] for b in b10]
    d_map = {}
    recs = []
    for li in range(4):
        dm = rng.uniform(0.0, 0.5, size=(64, 10)).astype(np.float32)
        dm[5, 2] = 99.0  # N9.3 SAFETY_BRAKE
        dm[9, 4] = 99.0  # N9.5 5_MIND
        d_map[li] = dm
        recs.append({"limiting_reagent_L": bids[1], "per_ingredient_shortfalls": {bid: 0.25 for bid in bids}})
    bund = {
        "receipt": {"n_layers": 4, "basis_ids": bids, "protected_basis_ids": ["N9.3", "N9.5"], "per_layer_recipes": recs},
        "neuron_cohen_d": d_map,
    }
    m_sel = MICRO.select_single_level_top256_mask(bund, swiglu_k=8, protected_exclude_frac=0.25)
    for li in range(4):
        assert len(m_sel[li]) == 8
        assert 5 not in m_sel[li] and 9 not in m_sel[li]
