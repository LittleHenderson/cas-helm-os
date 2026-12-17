import unittest
import helm_model_registry as MR


class Stage9PluggableModelSwitcherTests(unittest.TestCase):
    def test_builtin_catalog_covers_levels_1_2_3_and_preserves_organs(self):
        reg = MR.HELMPluggableModelRegistry()
        snap = reg.snapshot()
        self.assertTrue(snap["ok"])
        self.assertTrue(snap["strict_bf16_local_policy"])
        self.assertTrue(snap["cpu_quantization_forbidden"])
        levels = {m["level"] for m in snap["models"]}
        self.assertEqual(levels, {MR.LEVEL_1, MR.LEVEL_2, MR.LEVEL_3})
        for m in snap["models"]:
            self.assertTrue(m["triple_shield_locked"])
            self.assertEqual(tuple(m["immutable_organs_preserved"]), MR.IMMUTABLE_HELM_OS_ORGANS)

    def test_ssrf_and_quantization_and_raw_secret_strictly_blocked(self):
        reg = MR.HELMPluggableModelRegistry()
        for bad_url in (
            "http://169.254.169.254/latest/meta-data/",
            "https://169.254.169.254/latest/meta-data/",
            "http://127.0.0.1:8000/v1/chat",
            "https://localhost/v1/chat",
            "https://evil-ssrf-domain.example/v1/chat",
            "https://user:pass@openrouter.ai/api/v1/chat/completions",
            "https://openrouter.ai:8443/api/v1/chat/completions",
        ):
            r = reg.register_model(
                model_id="test/bad-url", display_name="Bad URL", provider="custom",
                endpoint_url=bad_url, level=MR.LEVEL_1, params_billions=70.0,
            )
            self.assertFalse(r["ok"], f"SSRF URL unexpectedly allowed: {bad_url}")

        for bad_quant in ("Q4_K_M", "GGUF", "INT4", "INT8", "AWQ", "GPTQ"):
            r = reg.register_model(
                model_id="test/quant-model", display_name="Quant Model", provider="custom",
                endpoint_url="https://openrouter.ai/api/v1/chat/completions",
                level=MR.LEVEL_3, params_billions=8.0, precision=bad_quant,
            )
            self.assertFalse(r["ok"], f"Quantization unexpectedly allowed: {bad_quant}")

        r_sec = reg.register_model(
            model_id="test/secret-leak", display_name="Secret Leak", provider="openrouter",
            endpoint_url="https://openrouter.ai/api/v1/chat/completions",
            level=MR.LEVEL_1, params_billions=70.0, api_key_env_var="sk-live-raw-secret-token-12345",
        )
        self.assertFalse(r_sec["ok"])

    def test_register_and_hot_swap_preserves_vault_and_five_mind(self):
        reg = MR.HELMPluggableModelRegistry()
        r = reg.register_model(
            model_id="mistralai/Mistral-Large-123B",
            display_name="Mistral Large 123B (OpenRouter)",
            provider="openrouter",
            endpoint_url="https://openrouter.ai/api/v1/chat/completions",
            level=MR.LEVEL_1,
            params_billions=123.0,
            precision="BF16",
            api_key_env_var="OPENROUTER_API_KEY",
        )
        self.assertTrue(r["ok"])
        sw = reg.select_active_model("mistralai/Mistral-Large-123B")
        self.assertTrue(sw["ok"])
        self.assertFalse(sw["switch"]["vault_reset"])
        self.assertTrue(sw["switch"]["meta_valve_intact"])
        self.assertTrue(sw["switch"]["five_mind_locked"])
        self.assertEqual(reg.snapshot()["active_model_id"], "mistralai/Mistral-Large-123B")


if __name__ == "__main__":
    unittest.main()
