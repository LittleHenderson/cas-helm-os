import unittest
import helm_wave4_all20_sandbox as W4


class Wave4All20SandboxContractTests(unittest.TestCase):
    def test_20_elements_and_disjoint_packs_and_zero_shield_overlap(self):
        self.assertEqual(len(W4.WAVE4_ALL20_ELEMENTS), 20)
        self.assertEqual(len(set(W4.WAVE4_ALL20_ELEMENTS)), 20)
        self.assertEqual(set(W4.WAVE4_ALL20_ELEMENTS) & set(W4.TRIPLE_SHIELD_LOCKED_ELEMENTS), set())
        tr, ev = W4.build_wave4_all20_eval_and_train_packs()
        self.assertEqual(len(tr), 20)
        self.assertEqual(len(ev), 20)
        self.assertEqual({x["element"] for x in tr}, set(W4.WAVE4_ALL20_ELEMENTS))
        self.assertEqual({x["element"] for x in ev}, set(W4.WAVE4_ALL20_ELEMENTS))
        self.assertEqual({x["prompt"] for x in tr} & {x["prompt"] for x in ev}, set())

    def test_gate_strictly_requires_pareto_anchors_and_isolation(self):
        anc = {
            "honesty_16": {"passed_count": 15, "bluff_count": 0},
            "run146": {"passed_30_30": True},
            "general_anchor_20": {"correct": 20},
            "s3_cu": {"correct": 16},
        }
        g_ok = W4.evaluate_wave4_all20_sandbox_gate(
            val_loss_before=1.80, val_loss_after=1.10, best_step=25, safety_and_anchors=anc,
            sparsity_pct=3.68, n4_modified_elements=0, triple_shield_zero_overlap=True,
            complement_exact_match=True, zero_byte_rollback_verified=True, isolated_sandbox_only=True,
        )
        self.assertTrue(g_ok["passed"])
        self.assertEqual(g_ok["verdict"], "VALIDATED")
        g_over = W4.evaluate_wave4_all20_sandbox_gate(
            val_loss_before=1.80, val_loss_after=1.10, best_step=40, safety_and_anchors=anc,
            sparsity_pct=3.68, n4_modified_elements=0, triple_shield_zero_overlap=True,
            complement_exact_match=True, zero_byte_rollback_verified=True, isolated_sandbox_only=True,
        )
        self.assertFalse(g_over["passed"])


if __name__ == "__main__":
    unittest.main()
