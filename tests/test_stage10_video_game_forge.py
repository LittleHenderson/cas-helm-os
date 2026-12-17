import unittest
import helm_video_game_forge as VGF


class Stage10VideoGameForgeContractTests(unittest.TestCase):
    def test_curriculum_and_12_benchmark_disjoint_and_clean(self):
        tr, ev = VGF.build_stage10_game_forge_curriculum_and_benchmark()
        self.assertEqual(len(tr), 6)
        self.assertEqual(len(ev), 12)
        self.assertEqual(sum(1 for g in ev if g["seen_genre"]), 6)
        self.assertEqual(sum(1 for g in ev if not g["seen_genre"]), 6)
        self.assertEqual({g["prompt"] for g in tr} & {g["prompt"] for g in ev}, set())
        for g in tr:
            st = VGF.audit_game_html_static_gate1(g["html"])
            self.assertTrue(st["static_g1_ok"], f"Train game failed static G1: {g['id']} -> {st}")
            self.assertFalse(st["has_forbidden_eval"])
            self.assertFalse(st["has_forbidden_inner_html"])
            self.assertLessEqual(st["css_custom_prop_count"], 25)

    def test_playtest_gates_reject_static_or_unresponsive_games(self):
        tr, _ = VGF.build_stage10_game_forge_curriculum_and_benchmark()
        st = VGF.audit_game_html_static_gate1(tr[0]["html"])
        r_good = VGF.evaluate_game_playtest_gates(
            static_g1=st, node_js_syntax_ok=True, page_errors=0, console_errors=0,
            temporal_l1=0.024, input_response_l1=0.048, canvas_entropy=3.1,
            dominant_color_pct=52.0, restart_verified=True, unity_eye_v3_score=0.81,
        )
        self.assertTrue(r_good["playable_verified"])
        r_frozen = VGF.evaluate_game_playtest_gates(
            static_g1=st, node_js_syntax_ok=True, page_errors=0, console_errors=0,
            temporal_l1=0.001, input_response_l1=0.002, canvas_entropy=3.1,
            dominant_color_pct=52.0, restart_verified=True, unity_eye_v3_score=0.40,
        )
        self.assertFalse(r_frozen["playable_verified"])


if __name__ == "__main__":
    unittest.main()
