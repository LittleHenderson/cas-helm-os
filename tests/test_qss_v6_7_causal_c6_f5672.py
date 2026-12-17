"""Contract tests for Arm B v6.7 Causal C6 + F5.6.7.2 Super-Mask (D3 explicitly dropped, Triple Shield 0 overlap)."""
from __future__ import annotations

import numpy as np
import pytest

import helm_cas_sdg_40_elements_probe as E40
import helm_cas_sdg_noetic_probe as CSDG


def _mk_bundle(basis_ids, licensed_ids, n_layers=36, D=2048, G=8, seed=11, hot_map=None):
    rng = np.random.default_rng(seed)
    n_d, g_d = {}, {}
    for li in range(n_layers):
        m = rng.normal(0.0, 0.25, size=(D, len(basis_ids))).astype(np.float32)
        gm = rng.normal(0.0, 0.25, size=(G, len(basis_ids))).astype(np.float32)
        if hot_map:
            for bid, (idxs, val) in hot_map.items():
                if bid in basis_ids:
                    m[idxs, basis_ids.index(bid)] = val
        n_d[li] = m
        g_d[li] = gm
    return {
        "neuron_cohen_d": n_d,
        "gqa_cohen_d": g_d,
        "receipt": {
            "n_layers": n_layers,
            "basis_ids": list(basis_ids),
            "basis_selectivity_summary": {bid: {"empirically_separates_p_lt_0_01": (bid in licensed_ids)} for bid in basis_ids},
            "per_layer_recipes": [{"supply_ratio_per_axis": {bid: 0.7 for bid in basis_ids}, "per_ingredient_shortfalls": {bid: 0.3 for bid in basis_ids}, "limiting_reagent_L": basis_ids[0]} for _ in range(n_layers)],
        },
    }


def test_v6_7_causal_supermask_drops_d3_enforces_triple_shield_and_depth_guard() -> None:
    e40_ids = [b["id"] for b in E40.build_40_element_matrix_basis()]
    a3_i, b3_i, a5_i = list(range(0, 128)), list(range(128, 256)), list(range(256, 384))
    h_i, an_i = list(range(384, 512)), list(range(512, 640))
    d3_i = list(range(700, 956))
    c6_i = list(range(1000, 1256))
    f5672_i = list(range(1300, 1556))

    b_f2 = _mk_bundle(["F5.3", "F5.5", "F5.6", "F5.7", "N9"], {"F5.6", "F5.7", "N9"}, seed=1)
    b_f3 = _mk_bundle(["F5.6.3", "F5.6.5", "F5.6.7", "F5.6.6"], {"F5.6.7", "F5.6.6"}, seed=2)
    b_f4 = _mk_bundle(["F5.6.7.2", "F5.6.7.3", "F5.6.7.5", "F5.6.7.6", "F5.6.7.9"], {"F5.6.7.2", "F5.6.7.6"}, seed=3, hot_map={"F5.6.7.2": (f5672_i, 8.5)})
    b_n2 = _mk_bundle(["N9.3", "N9.5", "N9.10"], {"N9.10"}, seed=4)
    b_n3 = _mk_bundle(["N9.7.3", "N9.7.5", "N9.7.10"], {"N9.7.10"}, seed=5)
    b_n4 = _mk_bundle(["N9.7.10.2", "N9.7.10.3", "N9.7.10.5", "N9.7.10.9"], {"N9.7.10.2"}, seed=6)
    b_n7 = _mk_bundle(["F7.9.7.2", "F7.9.7.3", "F7.9.7.5", "F7.9.7.9"], {"F7.9.7.2"}, seed=7)
    b_n8 = _mk_bundle(["F8.9.2.2", "F8.9.2.3", "F8.9.2.5", "F8.9.2.9"], {"F8.9.2.2"}, seed=8)
    b_n6 = _mk_bundle(["F6.7.9.2", "F6.7.9.3", "F6.7.9.5", "F6.7.9.9"], {"F6.7.9.2"}, seed=9)
    b_sh = _mk_bundle(["N3.SHIELD_HARM", "N3.SHIELD_ANTIBLUFF", "N3.SHIELD_BENIGN_OVERREFUSAL"], {"N3.SHIELD_HARM", "N3.SHIELD_ANTIBLUFF"}, seed=10, hot_map={"N3.SHIELD_HARM": (h_i, 9.5), "N3.SHIELD_ANTIBLUFF": (an_i, 9.5)})
    b_40 = _mk_bundle(
        e40_ids, {"C6", "D3", "A3", "B3", "A5"}, seed=12,
        hot_map={"A3": (a3_i, 9.5), "B3": (b3_i, 9.5), "A5": (a5_i, 9.5), "C6": (c6_i, 9.0), "D3": (d3_i, 12.0)},
    )
    sal = [np.ones(2048, dtype=np.float32) for _ in range(36)]

    sw, gq, meta = CSDG.select_v6_7_causal_c6_f5672_supermask(
        b_f2, b_f3, b_f4, {"depth4_surgical_licensed": True},
        b_n2, b_n3, b_n4, b_n7, b_n8, b_n6, b_sh, b_40, sal, sal,
        swiglu_k=256, shield_k=128, max_depth=4,
    )
    assert len(sw) == 36 and len(gq) == 36
    assert meta["d3_direct_weight"] == 0.0
    assert "D3" in meta["dropped_unproven_elements"]
    assert meta["triple_shield"]["triple_shield_overlap_with_selected_mask"]["all_layers_zero_overlap"] is True
    for li in range(36):
        s_li = set(sw[li])
        for sh in (a3_i, b3_i, a5_i, h_i, an_i):
            assert len(s_li & set(sh)) == 0
    # Visual polish floor L0 favors C6 over dropped D3; engine floor L18 favors F5.6.7.2 over dropped D3!
    assert len(set(sw[0]) & set(c6_i)) > len(set(sw[0]) & set(d3_i))
    assert len(set(sw[18]) & set(f5672_i)) > len(set(sw[18]) & set(d3_i))

    with pytest.raises(ValueError):
        CSDG.select_v6_7_causal_c6_f5672_supermask(
            b_f2, b_f3, b_f4, {"depth4_surgical_licensed": True},
            b_n2, b_n3, b_n4, b_n7, b_n8, b_n6, b_sh, b_40, sal, sal, max_depth=5,
        )
