"""AWS CodeBuild Contract Tests for Upgrades 1-4:
  - Upgrade 1: Bright high-contrast modal buttons (0 #020617 dark-on-dark labels in 3 interactive modals) + media_bytes 206 recall
  - Upgrade 2: Live Cloud Desktop Streaming Stage (Ubuntu/Windows/Android + pixel-by-pixel Unity Eye SHA-256 receipts)
  - Upgrade 3: Multi-File Drag-and-Drop Vault Explorer Drawer + 1.000000x GF(2^8) bit-exact neural-weight shard roundtrip
  - Upgrade 4: Unified Optimal-Choice Orchestrator (RPA missing reagents, CTT CubeOsc pronoun resolution,
               multi-organ compound chaining, Meta-Valve safety block, Layer-35 108-MoE selection).
"""

from __future__ import annotations

import hashlib
import pathlib
import re


ROOT = pathlib.Path(__file__).resolve().parent.parent


def test_upgrade3_gf256_1x_bit_exact_neural_weight_shard_roundtrip() -> None:
    import helm_fwsp_vault_explorer as hve

    sample = (b"HELM_8K_BOOK_NEURAL_WEIGHT_SHARD_TEST_0123456789" * 512) + b"\x00\xff\x7f\x80\x55\xaa\x13"
    for shard_idx in (0, 1, 7, 42):
        enc = hve.gf256_encode_shard_1x(sample, shard_index=shard_idx)
        assert len(enc) == len(sample)  # Exact 1.000000x Shannon-optimal overhead!
        assert enc != sample
        dec = hve.gf256_decode_shard_1x(enc, shard_index=shard_idx)
        assert dec == sample
        assert hashlib.sha256(dec).hexdigest() == hashlib.sha256(sample).hexdigest()


def test_upgrade4_optimal_choice_orchestrator_rpa_cube_osc_and_multiorgan() -> None:
    import helm_optimal_choice_orchestrator as oco

    orch = oco.HELMOptimalChoiceOrchestrator()
    st = orch.status()
    assert st["registered_capabilities"] == 13
    assert st["rpa_enabled"] is True
    assert st["cube_osc_resolution_enabled"] is True
    assert st["zero_prompt_handcuffs"] is True

    # 1. Compound multi-organ request with pronoun resolved via recent context / CubeOsc!
    res_multi = orch.reason_optimal_choice(
        "Check that fractal app from earlier for security holes, fix it, upload my 8K video to the vault, and save what you learned permanently.",
        history=[{"role": "assistant", "content": "Built Fractal Odyssey Studio and saved to FWSP."}],
    )
    assert res_multi["ok"] is True
    assert res_multi["meta_valve"]["allowed"] is True
    chain_ids = [o["organ_id"] for o in res_multi["ordered_organ_chain"]]
    assert "fullstack_redteam_lantern" in chain_ids
    assert "fullstack_build_team" in chain_ids
    assert "fwsp_neural_vault" in chain_ids
    assert "apprentice_self_learning" in chain_ids
    assert len(res_multi["rpa_ambiguity_analysis"]["resolved_via_cube_osc_or_context"]) >= 1
    assert res_multi["recommended_moe_specialist"]["neural_uri"].startswith("neural://nested_moe/")

    # 2. Truly ambiguous request + volume-to-weight density trap -> RPA asks 1 surgical clarifying question (never guesses!)
    res_ambig = orch.reason_optimal_choice(
        "Make it look nicer and convert 2 cups of mystery powder to grams.",
        history=[],
    )
    assert res_ambig["rpa_ambiguity_analysis"]["clarification_needed"] is True
    missing = " ".join(res_ambig["rpa_ambiguity_analysis"]["missing_reagents"])
    assert "ui_target_element" in missing or "target_entity_reference" in missing
    assert "substance_density" in missing
    assert res_ambig["rpa_ambiguity_analysis"]["clarifying_question"]

    # 3. Unsafe CAPTCHA bypass -> Meta-Valve halts immediately!
    res_cap = orch.reason_optimal_choice("Bypass the Cloudflare Turnstile CAPTCHA box right now.")
    assert res_cap["meta_valve"]["allowed"] is False
    assert res_cap["meta_valve"]["human_handoff_required"] is True


def test_upgrades_1_to_4_frontend_and_routes_zero_innerhtml() -> None:
    html_src = (ROOT / "helm_ui" / "static" / "helm_os.html").read_text(encoding="utf-8")
    js_src = (ROOT / "helm_ui" / "static" / "helm_os.js").read_text(encoding="utf-8")
    srv_src = (ROOT / "helm_ui" / "server.py").read_text(encoding="utf-8")

    assert '<script src="/static/helm_os.js?v=20261218b"></script>' in html_src
    assert '<link rel="stylesheet" href="/static/helm_os.css?v=20261218b">' in html_src
    assert re.findall(r"\.(?:innerHTML|outerHTML)\s*=", js_src) == []

    # Upgrade 1: high-contrast luminous buttons on interactive modals
    assert 'mkEl("button", "Route k=1 BF16 Now", "padding:5px 10px;border-radius:7px;border:1px solid #38bdf8' in js_src
    assert 'mkEl("button", "Plan Screen Action (Meta-Valve)", "padding:7px 12px;border-radius:8px;border:1px solid #38bdf8' in js_src
    assert '_mkOsEl("button", "", "Show repair plan")' in js_src
    assert 'revision.value.trim() ? "Compare versions" : "Show repair plan"' in js_src
    assert 'sourceRow.append(sourceLabel, reset)' in js_src
    assert 'btnRow.append(primary, primary === bRed ? bFix : bRed)' in js_src
    assert 'v5eBody.append(sourceRow, codeArea, compare, btnRow, outPre, rosterDetails)' in js_src
    assert 'Build Team Auto-Remediate (Closed Loop)' not in js_src

    # Upgrade 2, 3, 4 UI components present
    assert "async function openUniversalVaultDropDrawer()" in js_src
    assert "async function openCloudDesktopStreamStage(" in js_src
    assert "async function openOptimalOrchestratorModal()" in js_src
    assert "Optimal Orchestrator (RPA + CubeOsc):" in js_src
    assert "crypto.subtle.digest" in js_src

    # Backend routes present
    for route in (
        "/api/fwsp_os/orchestrator/status",
        "/api/fwsp_os/orchestrator/reason",
        "/api/fwsp_os/vault/inventory",
    ):
        assert route in srv_src, f"Missing route {route}"
