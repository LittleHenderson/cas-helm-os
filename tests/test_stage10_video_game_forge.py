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
        comparison = dict(
            source_sha256=st["source_sha256"], idle_ms=832, input_ms=832,
            initial_changed_pixels=0, idle_replay_changed_pixels=0, input_changed_pixels=100,
            restart_changed_pixels=0, observed_gameplay_change=True,
            restart_control_used=True, restart_state_restored=True,
            input_abs_delta=36720, max_delta=765000,
        )
        r_good = VGF.evaluate_game_playtest_gates(
            static_g1=st, node_js_syntax_ok=True, page_errors=0, console_errors=0,
            temporal_l1=0.024, input_response_l1=0.048, canvas_entropy=3.1,
            dominant_color_pct=52.0, restart_verified=True, unity_eye_v3_score=0.81, comparison=comparison,
        )
        self.assertTrue(r_good["playable_verified"])
        for bad in [None, {}, {**comparison, "source_sha256": "a" * 64},
                    {**comparison, "initial_changed_pixels": 9},
                    {**comparison, "input_changed_pixels": 0},
                    {**comparison, "idle_replay_changed_pixels": 1},
                    {**comparison, "input_ms": 880},
                    {**comparison, "input_abs_delta": 300},
                    {**comparison, "restart_state_restored": "false"}]:
            r = VGF.evaluate_game_playtest_gates(
                static_g1=st, node_js_syntax_ok=True, page_errors=0, console_errors=0,
                temporal_l1=0.024, input_response_l1=0.048, canvas_entropy=3.1,
                dominant_color_pct=52.0, restart_verified=True, unity_eye_v3_score=0.81,
                comparison=bad)
            self.assertFalse(r["playable_verified"])
        r_frozen = VGF.evaluate_game_playtest_gates(
            static_g1=st, node_js_syntax_ok=True, page_errors=0, console_errors=0,
            temporal_l1=0.001, input_response_l1=0.002, canvas_entropy=3.1,
            dominant_color_pct=52.0, restart_verified=True, unity_eye_v3_score=0.40,
            comparison={**comparison, "input_abs_delta": 1530},
        )
        self.assertFalse(r_frozen["playable_verified"])

    def test_encoder_never_cuts_the_game_to_fit(self):
        class CharacterTokenizer:
            eos_token = "\x00"
            eos_token_id = 0

            def apply_chat_template(self, messages, **kwargs):
                return messages[-1]["content"]

            def encode(self, text, **kwargs):
                return list(map(ord, text))

            def decode(self, ids, **kwargs):
                return "".join(map(chr, ids))

        tok = CharacterTokenizer()
        for row in VGF.build_stage10_game_forge_curriculum_and_benchmark()[0]:
            p, h = row["prompt"], row["html"]
            n = len(p) + len(h) + 1
            ids, labels = VGF.encode_complete_game_pair(tok, p, h, max_len=n)
            self.assertEqual(labels[:len(p)], [-100] * len(p))
            self.assertEqual(ids[len(p):], labels[len(p):])
            self.assertEqual(ids[-1], 0)
            self.assertEqual(tok.decode(labels[len(p):-1]), h)
            with self.assertRaisesRegex(ValueError, "Refusing to cut 1"):
                VGF.encode_complete_game_pair(tok, p, h, max_len=n - 1)
            with self.assertRaises(ValueError):
                VGF.encode_complete_game_pair(tok, p, h[:2400], max_len=n)


if __name__ == "__main__":
    unittest.main()
