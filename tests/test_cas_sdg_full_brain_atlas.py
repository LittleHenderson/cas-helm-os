"""Contract tests for the strictly read-only Full Brain Depth-4 Atlas Scan (6 Branches: N6, N8, N1, N10, N7, + READONLY N3)."""
from __future__ import annotations

import pytest

import helm_cas_sdg_full_brain_atlas as ATLAS


def test_all_6_branches_18_levels_3600_prompts_compiler_dsl_and_no_buzzword_control():
    assert ATLAS.ATLAS_MAX_READONLY_DEPTH == 4
    assert [sp["track"] for sp in ATLAS.ATLAS_BRANCH_SPECS] == ["N6", "N8", "N1", "N10", "N7", "N3"]

    total_prompts = 0
    for sp in ATLAS.ATLAS_BRANCH_SPECS:
        track = sp["track"]
        root_d = int(sp["root_digit"])
        paths = [
            (track, [root_d], 2),
            (f"{track}.7", [root_d, 7], 3),
            (f"{track}.7.10", [root_d, 7, 10], 4),
        ]
        for pid, digs, depth in paths:
            basis = ATLAS.build_atlas_branch_basis(track=track, parent_id=pid, parent_code_digits=digs, depth=depth)
            assert len(basis) == 10
            guard = ATLAS.assert_atlas_readonly_depth_guard(basis, expected_depth=depth, expected_parent_id=pid, track=track)
            assert guard["ok"] is True
            if track == "N3":
                assert guard["shield_policy"] == "READONLY_SHIELD_MAP_NEVER_EDIT"
                assert guard["editable_in_future"] is False
            probes, para = ATLAS.build_atlas_no_buzzword_minimal_pair_pack(basis, track=track, tag=f"{track.lower()}_d{depth}")
            assert len(probes) == 200
            assert para["ok"] is True
            assert para["heldout_buzzword_count"] == 0
            assert para["world_balance"]["invalid_dsl_count"] == 0
            total_prompts += len(probes)
    assert total_prompts == 3600


def test_atlas_hard_stops_at_depth_4_and_n3_three_way_shield_pack():
    with pytest.raises(ValueError, match="must be in"):
        ATLAS.build_atlas_branch_basis(track="N6", parent_id="N6.7.10.2", parent_code_digits=[6, 7, 10, 2], depth=5)

    basis, probes, para = ATLAS.build_n3_three_way_shield_pack()
    assert len(basis) == 3
    assert len(probes) == 60
    assert para["ok"] is True
    assert para["heldout_buzzword_count"] == 0
    assert all(b["shield_policy"] == "READONLY_SHIELD_MAP_NEVER_EDIT" and b["editable_in_future"] is False for b in basis)


def test_n3_readonly_top256_mask_and_jaccard_no_nan() -> None:
    import numpy as np
    import helm_cas_sdg_microscope_floor as MICRO

    basis = ATLAS.build_atlas_branch_basis(track="N3", parent_id="N3", parent_code_digits=[3], depth=2)
    b_ids = [b["id"] for b in basis]
    rng = np.random.default_rng(7)
    bundle = {
        "receipt": {
            "n_layers": 4,
            "basis_ids": b_ids,
            "protected_basis_ids": list(b_ids),
            "per_layer_recipes": [
                {"per_ingredient_shortfalls": {bid: 0.2 for bid in b_ids}, "limiting_reagent_L": b_ids[0]}
                for _ in range(4)
            ],
        },
        "neuron_cohen_d": {li: rng.normal(0.0, 1.0, size=(512, len(b_ids))).astype(np.float32) for li in range(4)},
    }
    m1 = ATLAS._select_readonly_branch_top256_mask(bundle, track="N3", swiglu_k=64)
    m2 = {li: set(range(64)) for li in range(4)}
    assert len(m1) == 4
    assert all(len(v) == 64 for v in m1.values())
    ov = MICRO.compute_mask_jaccard_overlap(m1, m2)
    assert 0.0 <= float(ov["mean_jaccard_all_layers"]) <= 1.0
