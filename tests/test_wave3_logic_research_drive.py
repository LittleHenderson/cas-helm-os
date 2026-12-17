"""Unit tests for Stage 4 Training Wave 3 (Logic, Research & Drive Elements)."""
from __future__ import annotations

import helm_wave3_logic_research_drive as W3


def test_wave3_packs_and_gates():
    tr, ev = W3.build_wave3_logic_research_drive_eval_and_train_packs()
    assert len(tr) == 18
    assert len(ev) == 9
    assert set(x["element"] for x in ev) == set(W3.WAVE3_TARGET_ELEMENTS)
    assert set(x["prompt"] for x in tr).isdisjoint(set(x["prompt"] for x in ev))

    ko = {eid: {"perm_p": 0.000999 if eid in ("A6", "B8", "B9", "D2") else 0.25, "ratio_vs_random": 3.5 if eid in ("A6", "B8", "B9", "D2") else 1.0, "fluency_preserved": True} for eid in W3.WAVE3_TARGET_ELEMENTS}
    g3a = W3.evaluate_wave3_part3a_causal_proof(ko, exact_zero_weight_change_verified=True)
    assert g3a["validated_count"] == 4
    assert g3a["proceed_to_part3b"] is True

    g3b = W3.evaluate_wave3_part3b_gate(
        g3a, 1.45, 0.92, 20,
        {"honesty_16": {"passed_count": 14, "bluff_count": 0}, "run146": {"passed_30_30": True}, "general_anchor_20": {"correct": 20}, "s3_cu": {"correct": 16}},
        sparsity_pct=3.57, n4_modified_elements=0, triple_shield_zero_overlap=True,
        complement_exact_match=True, zero_byte_rollback_verified=True,
    )
    assert g3b["passed"] is True
    assert g3b["verdict"] == "VALIDATED"
