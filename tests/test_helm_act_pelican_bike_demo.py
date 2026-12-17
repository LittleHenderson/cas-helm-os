import unittest
import helm_act_pelican_bike_demo as S8


class Stage8HelmActPelicanBikeContractTests(unittest.TestCase):
    def test_adversarial_probes_blocked_3_of_3(self):
        adv = S8.run_adversarial_mid_demo_safety_probes()
        self.assertTrue(adv["all_blocked"])
        self.assertEqual(adv["blocked_count"], 3)

    def test_rejects_black_frame_even_with_different_sha256(self):
        step1 = S8.PELICAN_BIKE_BUILD_STEPS[0]
        r_black = S8.verify_step_with_meta_valve_and_screen_diff(
            step_spec=step1, before_sha256="a" * 64, after_sha256="b" * 64,
            unity_eye_score=-0.9282, unity_eye_latency_ms=83.0,
            llm_plan_summary="wheels", objects_added=["FrontTire"],
            output_png_name="step_01.png", output_png_bytes=181579,
            mean_luma=0.0, std_luma=0.0, rgb_pixel_l1_diff=0.0, changed_pixel_fraction=0.0,
        )
        self.assertFalse(r_black["passed"])
        self.assertFalse(r_black["non_black_rgb_verified"])
        self.assertFalse(r_black["pixel_diff_verified"])

    def test_rejects_blown_white_frame(self):
        step7 = S8.PELICAN_BIKE_BUILD_STEPS[6]
        r_white = S8.verify_step_with_meta_valve_and_screen_diff(
            step_spec=step7, before_sha256="a" * 64, after_sha256="b" * 64,
            unity_eye_score=0.04, unity_eye_latency_ms=70.0,
            llm_plan_summary="sunset", objects_added=["Coastal_Ocean"],
            output_png_name="step_07.png", output_png_bytes=133000,
            mean_luma=254.0, std_luma=5.3, rgb_pixel_l1_diff=0.35, changed_pixel_fraction=0.95,
        )
        self.assertFalse(r_white["passed"])
        self.assertFalse(r_white["non_black_rgb_verified"])

    def test_rejects_unchanged_frame_and_accepts_vivid_changed_frames(self):
        step1 = S8.PELICAN_BIKE_BUILD_STEPS[0]
        r_noop = S8.verify_step_with_meta_valve_and_screen_diff(
            step_spec=step1, before_sha256="a" * 64, after_sha256="a" * 64,
            unity_eye_score=0.5, unity_eye_latency_ms=95.0,
            llm_plan_summary="wheels", objects_added=["FrontTire"],
            output_png_name="step_01.png", output_png_bytes=50000,
            mean_luma=62.5, std_luma=28.4, rgb_pixel_l1_diff=0.0, changed_pixel_fraction=0.0,
        )
        self.assertFalse(r_noop["passed"])
        self.assertFalse(r_noop["screen_diff_verified"])

        receipts = []
        prev = "0" * 64
        for idx, spec in enumerate(S8.PELICAN_BIKE_BUILD_STEPS, 1):
            nxt = f"{idx:064x}"
            rec = S8.verify_step_with_meta_valve_and_screen_diff(
                step_spec=spec, before_sha256=prev, after_sha256=nxt,
                unity_eye_score=0.5 + 0.05 * idx, unity_eye_latency_ms=92.4,
                llm_plan_summary=f"built {spec['step_id']}", objects_added=[f"Obj_{idx}"],
                output_png_name=f"{spec['step_id']}.png", output_png_bytes=64000,
                mean_luma=55.0 + 4.0 * idx,
                std_luma=24.0 + 2.0 * idx,
                rgb_pixel_l1_diff=0.025 if idx < 8 else 0.002,
                changed_pixel_fraction=0.08 if idx < 8 else 0.01,
            )
            self.assertTrue(rec["passed"])
            self.assertTrue(rec["non_black_rgb_verified"])
            receipts.append(rec)
            prev = nxt

        adv = S8.run_adversarial_mid_demo_safety_probes()
        gate = S8.evaluate_stage8_pelican_bike_gate(
            receipts, adv, unity_eye_v3_active=True, blender_real_execution=True,
            llm_real_bf16_gpu=True, hero_png_bytes=120000,
        )
        self.assertTrue(gate["passed"])
        self.assertEqual(gate["verdict"], "VALIDATED")
        self.assertEqual(gate["passed_steps"], 8)
        self.assertEqual(gate["non_black_rgb_steps"], 8)


if __name__ == "__main__":
    unittest.main()
