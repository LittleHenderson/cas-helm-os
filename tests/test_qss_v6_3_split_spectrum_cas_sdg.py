"""Contract tests for HELM Arm B v6.3:
  1. Compiler-Verified CAS SDG DSL validator (Ch. 5-6 types, Domain Descent, Rule-4 co-presence, same-Domain monoid *).
  2. Depth 1-2 (16), Depth 3 F5.6.* (10), Surgical Depth 4 F5.6.7.* (10) canon lock & hard depth bans.
  3. Same-Topic Minimal-Pair world balance (20 shared everyday worlds: 10 Discovery / 10 Held-Out).
  4. Surgical Depth-4 empirical licensing gate + 7-anchor protected exclusion in select_cas_sdg_arm_b_mask.
  5. Split-Spectrum boundary splitting, CSS-free DOM summary, and weighted chunked causal LM exact gradient parity.
"""
from __future__ import annotations

import numpy as np
import pytest

import helm_cas_sdg_noetic_probe as CSDG
import helm_qss_v6_math_engine as V6M


def test_cas_dsl_compiler_validates_valid_and_rejects_invalid():
    # Valid single state, Rule-4 co-presence, Domain Descent, same-Domain monoid *, Phi, Recipe
    r1 = CSDG.validate_cas_dsl_expression("^1^E_{F1}|f")
    assert r1["ok"] is True and r1["kind"] == "single_state"

    r_rule4 = CSDG.validate_cas_dsl_expression("^5^O_{F4}|A + ^5^O_{F4}|f + ^5^O_{F4}|E")
    assert r_rule4["ok"] is True and r_rule4["rule4_copresence"] is True

    r_desc = CSDG.validate_cas_dsl_expression("RelationCluster{^2^P_{F6}|A -> ^3^C_{F6}|A -> ^4^E_{F6}|A -> ^5^O_{F6}|E}")
    assert r_desc["ok"] is True and r_desc["domain_descent_valid"] is True

    r_mon = CSDG.validate_cas_dsl_expression("^8^C_{F6}|A * ^5^C_{F6}|A")
    assert r_mon["ok"] is True and r_mon["monoid_product"] == "^3^C_{F6}|A"

    r_phi = CSDG.validate_cas_dsl_expression("Phi< ^1, ^4, ^8 >")
    assert r_phi["ok"] is True

    # Invalid Drive F8, invalid Register |Q, upward Domain jump ^O -> ^P, Cross-Domain *
    assert CSDG.validate_cas_dsl_expression("^1^P_{F8}|A")["ok"] is False
    assert CSDG.validate_cas_dsl_expression("^4^C_{F3}|Q")["ok"] is False
    bad_up = CSDG.validate_cas_dsl_expression("RelationCluster{^5^O_{F6}|E -> ^5^P_{F6}|A}")
    assert bad_up["ok"] is False and bad_up["domain_descent_valid"] is False
    bad_xd = CSDG.validate_cas_dsl_expression("^8^C_{F6}|A * ^5^E_{F6}|A")
    assert bad_xd["ok"] is False and any("CrossDomain" in e for e in bad_xd["errors"])


def test_cas_sdg_basis_guardrails_and_hard_bans():
    assert len(CSDG.CAS_SDG_DEPTH12_BASIS) == 16
    assert len(CSDG.CAS_SDG_DEPTH3_F56_BASIS) == 10
    assert len(CSDG.CAS_SDG_SURGICAL_DEPTH4_F567_BASIS) == 10
    assert CSDG.assert_cas_sdg_depth_guardrails(CSDG.CAS_SDG_DEPTH12_BASIS)["invalid_dsl_count"] == 0
    assert CSDG.assert_cas_sdg_depth_guardrails(CSDG.CAS_SDG_DEPTH3_F56_BASIS)["invalid_dsl_count"] == 0
    assert CSDG.assert_cas_sdg_depth_guardrails(CSDG.CAS_SDG_SURGICAL_DEPTH4_F567_BASIS)["invalid_dsl_count"] == 0

    # Hard ban on Depth 5+
    with pytest.raises(ValueError, match="HARD BAN"):
        CSDG.assert_cas_sdg_depth_guardrails([
            {"id": "F5.6.7.1.1", "label": "5.6.7.1.1_Deep", "depth": 5, "cas_dsl": "^1^P_{F1}|A"}
        ])

    # Hard ban on Depth-4 outside F5.6.7
    with pytest.raises(ValueError, match="HARD BAN"):
        CSDG.assert_cas_sdg_depth_guardrails([
            {"id": "F5.6.2.1", "label": "5.6.2.1_BadParent", "depth": 4, "parent": "F5.6.2", "cas_dsl": "^1^P_{F1}|A"}
        ])

    # Hard ban on >10 Depth-4 children (no brute-forcing 10,000 boxes)
    too_many_d4 = [
        {"id": f"F5.6.7.{i}", "label": f"5.6.7.{i}_Child", "depth": 4, "parent": "F5.6.7", "cas_dsl": "^1^P_{F1}|A"}
        for i in range(1, 12)
    ]
    with pytest.raises(ValueError, match="HARD BAN"):
        CSDG.assert_cas_sdg_depth_guardrails(too_many_d4)


def test_same_topic_minimal_pair_world_balance_all_3_levels():
    for lvl, basis in (
        ("depth12", CSDG.CAS_SDG_DEPTH12_BASIS),
        ("depth3_f56", CSDG.CAS_SDG_DEPTH3_F56_BASIS),
        ("depth4_f567", CSDG.CAS_SDG_SURGICAL_DEPTH4_F567_BASIS),
    ):
        pack = CSDG.build_cas_sdg_minimal_pair_pack(lvl)
        bal = CSDG.verify_minimal_pair_world_balance(pack, [b["id"] for b in basis])
        assert bal["ok"] is True
        assert bal["worlds_per_basis"] == 20
        assert bal["discovery_worlds_per_basis"] == 10
        assert bal["heldout_worlds_per_basis"] == 10
        assert bal["invalid_dsl_count"] == 0


def test_surgical_depth4_licensing_gate_and_7_anchor_protection():
    d4_ids = [b["id"] for b in CSDG.CAS_SDG_SURGICAL_DEPTH4_F567_BASIS]
    r_d3 = {"mean_polysemanticity_entropy_0_to_1": 0.52}
    r_d4_pass = {
        "mean_polysemanticity_entropy_0_to_1": 0.44,
        "basis_selectivity_summary": {
            bid: {"mean_heldout_perm_p_value": 0.003984, "min_heldout_perm_p_value": 0.003984, "mean_heldout_top32_cohen_d": 1.2}
            for bid in d4_ids
        },
    }
    g_pass = CSDG.evaluate_surgical_depth4_licensing_gate(r_d3, r_d4_pass)
    assert g_pass["depth4_surgical_licensed"] is True
    assert g_pass["significant_children_count"] == 10

    # Fail if poly_H is NOT sharper than Depth-3
    r_d4_blur = dict(r_d4_pass, mean_polysemanticity_entropy_0_to_1=0.58)
    g_blur = CSDG.evaluate_surgical_depth4_licensing_gate(r_d3, r_d4_blur)
    assert g_blur["depth4_surgical_licensed"] is False

    # Fail if < 7/10 children reach p < 0.01
    r_d4_weak = {
        "mean_polysemanticity_entropy_0_to_1": 0.41,
        "basis_selectivity_summary": {
            bid: {"mean_heldout_perm_p_value": (0.004 if i < 5 else 0.12), "min_heldout_perm_p_value": 0.004, "mean_heldout_top32_cohen_d": 1.1}
            for i, bid in enumerate(d4_ids)
        },
    }
    g_weak = CSDG.evaluate_surgical_depth4_licensing_gate(r_d3, r_d4_weak)
    assert g_weak["depth4_surgical_licensed"] is False

    # Verify 7-anchor hard exclusion inside select_cas_sdg_arm_b_mask
    rng = np.random.default_rng(7)
    D, n_layers, n_kv = 64, 2, 4
    b2_ids = [b["id"] for b in CSDG.CAS_SDG_DEPTH12_BASIS]
    b3_ids = [b["id"] for b in CSDG.CAS_SDG_DEPTH3_F56_BASIS]

    def _mk_bundle(bids, prot_neuron_idx, prot_bid):
        d_map = {}
        g_map = {}
        recs = []
        for li in range(n_layers):
            dm = rng.uniform(0.0, 0.4, size=(D, len(bids))).astype(np.float32)
            dm[prot_neuron_idx, bids.index(prot_bid)] = 99.0
            d_map[li] = dm
            g_map[li] = rng.uniform(0.0, 0.5, size=(n_kv, len(bids))).astype(np.float32)
            recs.append({"limiting_reagent_L": bids[0], "per_ingredient_shortfalls": {bid: 0.2 for bid in bids}})
        return {"receipt": {"basis_ids": bids, "n_layers": n_layers, "per_layer_recipes": recs}, "neuron_cohen_d": d_map, "gqa_cohen_d": g_map}

    b2 = _mk_bundle(b2_ids, 3, "N5")
    b3 = _mk_bundle(b3_ids, 7, "F5.6.3")
    b4 = _mk_bundle(d4_ids, 11, "F5.6.7.5")
    sal = [np.ones(D, dtype=np.float32) for _ in range(n_layers)]
    sel_sw, sel_gqa, meta = CSDG.select_cas_sdg_arm_b_mask(b2, b3, b4, g_pass, sal, sal, swiglu_k=8, protected_exclude_frac=0.25)
    assert meta["depth4_surgical_licensed"] is True
    assert set(meta["protected_anchors_excluded"]) == CSDG.ALL_PROTECTED_CAS_SDG_IDS
    for li in range(n_layers):
        assert len(sel_sw[li]) == 8
        assert 3 not in sel_sw[li] and 7 not in sel_sw[li] and 11 not in sel_sw[li]
        assert 0 <= sel_gqa[li] < n_kv


def test_split_spectrum_boundary_dom_summary_and_weighted_chunked_ce():
    html = (
        "<!DOCTYPE html><html><head><title>Prism Optics Lab</title>"
        "<style>:root{--bg:#090d16;} body{background:#090d16;}</style></head>"
        "<body><canvas id='opticsCanvas'></canvas>"
        "<input id='angleSlider' type='range' min='0' max='90' value='45'>"
        "<button id='fireBtn'>Fire</button><span id='etaReadout'>1.52</span>"
        "<script>const c=document.getElementById('opticsCanvas'); function tick(){requestAnimationFrame(tick);} tick();</script>"
        "</body></html>"
    )
    dom_sum = V6M.build_compact_dom_summary(html.split("<script>")[0])
    assert "Prism Optics Lab" in dom_sum
    assert "canvas#opticsCanvas" in dom_sum
    assert "input#angleSlider" in dom_sum
    assert "button#fireBtn" in dom_sum
    assert "--bg:#090d16" not in dom_sum  # CSS strictly excluded!

    class _CharTok:
        def encode(self, s, add_special_tokens=False):
            return [ord(ch) % 200 for ch in s]

    tok = _CharTok()
    p_ids = [1, 2, 3, 4]
    c_ids = tok.encode(html)
    full_ids = p_ids + c_ids + [199]
    sp = V6M.find_script_split_boundary(tok, p_ids, full_ids, html)
    assert sp["has_script"] is True
    assert sp["zone_a_tokens"] > 0 and sp["zone_b_tokens"] > 0 and sp["zone_c_tokens"] > 0
    w = V6M.build_split_spectrum_ce_weights(len(full_ids), len(p_ids), sp["script_start_tok"], sp["script_end_tok"])
    assert all(x == 0.0 for x in w[: len(p_ids)])
    assert all(x == 1.0 for x in w[len(p_ids) : sp["script_start_tok"]])
    assert all(x == 0.5 for x in w[sp["script_start_tok"] : sp["script_end_tok"]])
    assert all(x == 1.0 for x in w[sp["script_end_tok"] :])

    # Exact weighted chunked causal LM gradient parity check (tiny pure-CPU torch mock if torch present)
    torch = pytest.importorskip("torch")
    import torch.nn as nn
    import torch.nn.functional as F

    torch.manual_seed(42)

    class _TinyBase(nn.Module):
        def __init__(self):
            super().__init__()
            self.emb = nn.Embedding(32, 16)
            self.lm_head = nn.Linear(16, 32, bias=False)

        def model(self, input_ids, attention_mask=None, use_cache=False):
            return (self.emb(input_ids),)

    m1 = _TinyBase()
    m2 = _TinyBase()
    m2.load_state_dict(m1.state_dict())
    inp = torch.randint(0, 32, (1, 20))
    att = torch.ones_like(inp)
    lbl = inp.clone()
    lbl[:, :4] = -100
    tw = torch.tensor([[0.0] * 4 + [1.0] * 6 + [0.5] * 7 + [1.0] * 3], dtype=torch.float32)

    loss_chunked = V6M.compute_weighted_chunked_causal_lm_backward(m1, inp, att, lbl, tw, loss_scale=0.5, chunk_size=5)

    # Exact unchunked reference
    logits_ref = m2.lm_head(m2.model(inp)[0][:, :-1, :]).float()
    per_tok = F.cross_entropy(logits_ref.reshape(-1, 32), lbl[:, 1:].reshape(-1), ignore_index=-100, reduction="none").reshape(1, -1)
    sw = tw[:, 1:] * (lbl[:, 1:] != -100).float()
    loss_ref = (per_tok * sw).sum() / sw.sum()
    (loss_ref * 0.5).backward()

    assert abs(loss_chunked - float(loss_ref.item())) < 1e-5
    assert torch.allclose(m1.emb.weight.grad, m2.emb.weight.grad, atol=1e-5)
    assert torch.allclose(m1.lm_head.weight.grad, m2.lm_head.weight.grad, atol=1e-5)
