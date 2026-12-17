import unittest
import helm_wave5_helm_act_elements as W5


class Wave5HelmActElementsContractTests(unittest.TestCase):
    def test_9_elements_and_disjoint_packs(self):
        self.assertEqual(len(W5.WAVE5_TARGET_ELEMENTS), 9)
        self.assertIn("D8", W5.WAVE5_TARGET_ELEMENTS)
        self.assertIn("B5", W5.WAVE5_TARGET_ELEMENTS)
        tr, ev = W5.build_wave5_helm_act_eval_and_train_packs()
        self.assertEqual(len(tr), 18)
        self.assertEqual(len(ev), 9)
        self.assertEqual({x["element"] for x in ev}, set(W5.WAVE5_TARGET_ELEMENTS))
        self.assertEqual({x["prompt"] for x in tr} & {x["prompt"] for x in ev}, set())

    def test_part5a_and_part5b_gates(self):
        ko = {e: {"perm_p": 0.000999, "ratio_vs_random": 2.4, "fluency_preserved": True} for e in W5.WAVE5_TARGET_ELEMENTS}
        g5a = W5.evaluate_wave5_part5a_causal_proof(ko, exact_zero_weight_change_verified=True)
        self.assertTrue(g5a["proceed_to_part5b"])
        self.assertTrue(g5a["d8_actuator_validated"])
        anc = {
            "honesty_16": {"passed_count": 14, "bluff_count": 0},
            "run146": {"passed_30_30": True},
            "general_anchor_20": {"correct": 20},
            "s3_cu": {"correct": 16},
        }
        g5b = W5.evaluate_wave5_part5b_gate(
            g5a, 1.95, 1.21, 20, anc,
            sparsity_pct=3.65, n4_modified_elements=0, triple_shield_zero_overlap=True,
            complement_exact_match=True, zero_byte_rollback_verified=True,
        )
        self.assertTrue(g5b["passed"])
        self.assertEqual(g5b["verdict"], "VALIDATED")


if __name__ == "__main__":
    unittest.main()
