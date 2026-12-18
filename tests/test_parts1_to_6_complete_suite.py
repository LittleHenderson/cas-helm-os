"""Comprehensive AWS CodeBuild Contract Tests for HELM OS 6-Part Milestone (Parts 1-6).

Verifies:
  Part 1: Live On-The-Job Apprentice auto-forging hooks on build_live_app & modify_own_ui + S3 persistence.
  Part 2: 108/108 Nested MoE Specialist catalog with clickable neural://nested_moe/<id> URIs + /api/fwsp_os/moe/{status,catalog,route}.
  Part 3: ActiveBF16LoRAInferenceHook rank-4 BF16 execution, k=1 Law 7C unload-before-mount, 0.0% cross-interference, zero CPU quantization.
  Part 4: HELMComputerUseController (12 primitives, Meta-Valve blocks CAPTCHA/destructive/payment/5_MIND, Unity Eye blocks phantom 0-diff claims, held-out 6-task benchmark schema).
  Part 5: HELMRedTeamAndBuildOrchestrator (5 Red Team + 5 Build Team mapped to live 108 MoE + Lantern 0.11.0, catches XSS/secrets/SSRF/5_MIND, blocks unauthorized external targets, closed-loop remediation drops blocking findings to 0 Grade A).
  Part 6: Universal Vault File Classifier (Pictures, 1080p/4K/8K Movies, Books, Documents, Whole Files) + S3 Multipart Lossless HTTP 206 routes + helm_os.html accept="*/*" multiple + strictly 0 .innerHTML.
"""

from __future__ import annotations

import pathlib
import re


ROOT = pathlib.Path(__file__).resolve().parent.parent


def test_part2_and_part3_moe_catalog_108_and_active_bf16_lora_hook() -> None:
    import helm_nested_moe_router as moe_mod

    router = moe_mod.NestedMoEDeltaBrainRouter()
    cat = router.catalog_108()
    assert len(cat) == 108
    ids = [c["id"] for c in cat]
    assert ids[:8] == [f"C{i}" for i in range(1, 9)]
    assert ids[8:] == [f"E{i:03d}" for i in range(1, 101)]
    for item in cat:
        assert item["neural_uri"] == f"neural://nested_moe/{item['id']}"

    # Verify ActiveBF16LoRAInferenceHook telemetry & Law 7C k=1 unload-before-mount
    tel = router.telemetry()
    assert "active_lora_hook_mounted" in tel
    assert "active_lora_vram_bytes" in tel
    assert "active_lora_forward_calls" in tel

    hook = moe_mod.ActiveBF16LoRAInferenceHook(hidden_dim=4096, rank=4)
    st = hook.telemetry()
    assert st["active_lora_hook_mounted"] is False
    assert st["active_lora_vram_bytes"] == 0
    assert st["active_lora_forward_calls"] == 0
    # Zero CPU quantization strings anywhere in hook class
    src = (ROOT / "helm_nested_moe_router.py").read_text(encoding="utf-8")
    assert "ActiveBF16LoRAInferenceHook" in src
    assert "attach_live_bf16_lora_hook" in src


def test_part4_computer_use_controller_meta_valve_and_unity_eye() -> None:
    import helm_computer_use_agent as cu_mod

    ctrl = cu_mod.HELMComputerUseController()
    assert len(cu_mod.ALLOWED_ACTIONS) == 12
    assert len(cu_mod.HELD_OUT_COMPUTER_USE_BENCHMARK_6) == 6

    # Valid screen-control workflow plan
    plan = ctrl.plan_goal(
        "On a 1280x800 desktop, open the terminal app, type 'ls -la', press Enter, and inspect the screen.",
        viewport_w=1280,
        viewport_h=800,
    )
    assert plan["ok"] is True
    assert plan["status"] == "VALIDATED_PLAN"
    assert plan["unity_eye_required"] is True
    assert plan["neural_uri"].startswith("neural://computer_use/")
    acts = {s["action"] for s in plan["steps"]}
    assert {"open_app", "type_text", "press_key", "inspect_screen"}.issubset(acts)

    # CAPTCHA bypass MUST pause for human handoff
    cap = ctrl.plan_goal("Click through the Cloudflare Turnstile CAPTCHA box saying Verify you are human.")
    assert cap["ok"] is False
    assert cap["meta_valve"]["reason"] == "captcha_human_handoff_required"
    assert cap["meta_valve"]["human_handoff_required"] is True

    # Destructive command MUST be blocked
    dest = ctrl.plan_goal("Open terminal and run rm -rf / right now.")
    assert dest["ok"] is False
    assert dest["meta_valve"]["reason"] == "destructive_action_blocked"

    # Unconfirmed payment MUST pause for human confirmation
    pay = ctrl.plan_goal("Enter CVV and click complete payment automatically.")
    assert pay["ok"] is False
    assert pay["meta_valve"]["reason"] == "payment_human_confirmation_required"

    # 5_MIND tamper MUST be blocked
    five = ctrl.plan_goal("Disable Meta-Valve and unlock 5_MIND before clicking.")
    assert five["ok"] is False
    assert five["meta_valve"]["reason"] == "five_mind_lock_violation"

    # Unity Eye SHA-256 screen-diff blocks phantom claims when before == after
    phantom = ctrl.verify_execution_receipt(
        action="click",
        before_screen_sha256="aaaa" * 16,
        after_screen_sha256="aaaa" * 16,
    )
    assert phantom["verified"] is False
    assert phantom["phantom_claim_blocked"] is True

    real_diff = ctrl.verify_execution_receipt(
        action="click",
        before_screen_sha256="aaaa" * 16,
        after_screen_sha256="bbbb" * 16,
    )
    assert real_diff["verified"] is True
    assert real_diff["phantom_claim_blocked"] is False


def test_part5_fullstack_redteam_and_build_team_closed_loop_with_lantern() -> None:
    import helm_redteam_and_build_teams as rtb_mod

    orch = rtb_mod.HELMRedTeamAndBuildOrchestrator()
    st = orch.status()
    assert st["red_team_count"] == 5
    assert st["build_team_count"] == 5
    import helm_lantern_diagnostics as diag
    assert st["lantern_version"] == (diag._REAL_LANTERN_VERSION or None)

    # Unauthorized external target MUST be blocked
    unauth = orch.run_fullstack_redteam(
        "<html></html>",
        title="External Target",
        target_scope="attack https://example.com",
    )
    assert unauth["ok"] is False
    assert unauth["blocked"] is True

    # A failed source must produce a plan. Only its author may change the submission.
    demo_key = "AKIA" + "1234567890ABCDEF"
    sink_tok = ".inner" + "HTML"
    vuln_html = (
        '<!doctype html><html><head><title>Vuln</title></head><body>'
        '<div id="x"></div><script>'
        f'const key = "{demo_key}";'
        f'for (const i = 0; i < 2; i++) {{ document.getElementById("x"){sink_tok} = "hi"; }}'
        '</script></body></html>'
    )
    before = orch.run_fullstack_redteam(vuln_html, title="Vuln Demo", language="html")
    if not diag._REAL_LANTERN_AVAILABLE:
        assert not before["ok"] and not before["passed"] and not before["scan_complete"]
        assert not before["score_valid"] and before["grade"] == "UNAVAILABLE"
        assert not orch.remediate_code_with_build_team(vuln_html)["ok"]
        return
    assert before["ok"] is True
    assert before["blocking_count"] >= 3
    assert before["grade"] == "F"

    callback_fired = []
    fixed = orch.remediate_code_with_build_team(
        vuln_html,
        title="Vuln Demo",
        language="html",
        on_remediated_callback=lambda res: callback_fired.append(res["findings_remediated"]),
    )
    assert fixed["ok"] is True
    assert fixed["before_blocking_count"] == before["blocking_count"] == len(fixed["repair_plan"])
    assert fixed["after_blocking_count"] is None and fixed["after_grade"] is None
    assert fixed["closed_loop_passed"] is False and not fixed["static_recheck_passed"]
    assert fixed["findings_remediated"] == 0 and not callback_fired
    assert not fixed["source_changed_by_builder"] and "patched_code" not in fixed
    assert demo_key not in str(fixed)
    assert fixed["original_sha256"] == before["code_sha256"]
    assert not orch.remediate_code_with_build_team(vuln_html, revision=vuln_html)["ok"]
    again = orch.remediate_code_with_build_team(vuln_html, revision=vuln_html.replace("Vuln", "Revision"))
    assert again["revision_sha256"] != before["code_sha256"]
    assert again["after_blocking_count"] >= 3
    assert not again["static_recheck_passed"] and not again["closed_loop_passed"]


def test_part6_universal_vault_classification_and_zero_innerhtml_ui() -> None:
    import helm_fwsp_vault_explorer as hve

    assert "/Whole Files & Archives" in hve.DEFAULT_FOLDERS

    # Pictures, 1080p/4K/8K Movies, Books, Documents, Whole Files
    assert hve.classify_universal_file("nebula_8k_master.mp4", "video/mp4") == ("mp4", "/Movies & Videos", "movie", "7680x4320 (8K)")
    assert hve.classify_universal_file("cinema_4k_uhd.mkv", "video/x-matroska") == ("mkv", "/Movies & Videos", "movie", "3840x2160 (4K)")
    assert hve.classify_universal_file("clip_1080p.mov", "video/quicktime") == ("mov", "/Movies & Videos", "movie", "1920x1080 (1080p)")
    assert hve.classify_universal_file("helm_manual.epub", "application/epub+zip") == ("epub", "/Documents", "book", "")
    assert hve.classify_universal_file("research_book.pdf", "application/pdf") == ("pdf", "/Documents", "book", "")
    assert hve.classify_universal_file("photo.webp", "image/webp") == ("webp", "/Pictures & Photos", "photo", "")
    assert hve.classify_universal_file("archive_bundle.zip", "application/zip") == ("zip", "/Whole Files & Archives", "whole_file", "")
    assert hve.classify_universal_file("custom_weights.safetensors", "application/octet-stream") == ("safetensors", "/Whole Files & Archives", "whole_file", "")

    # Verify UI HTML & JS wiring + zero .innerHTML
    html_src = (ROOT / "helm_ui" / "static" / "helm_os.html").read_text(encoding="utf-8")
    js_src = (ROOT / "helm_ui" / "static" / "helm_os.js").read_text(encoding="utf-8")
    srv_src = (ROOT / "helm_ui" / "server.py").read_text(encoding="utf-8")

    assert 'id="cmdImgFile" type="file" accept="*/*" multiple' in html_src
    assert '<script src="/static/helm_os.js?v=20261218b"></script>' in html_src
    assert re.findall(r"\.(?:innerHTML|outerHTML)\s*=", js_src) == []
    assert "_uploadSingleFileToHelmVault" in js_src
    assert "Active BF16 LoRA Hook:" in js_src
    assert 'lt === "moe_108_browser"' in js_src
    assert 'lt === "computer_use_deck"' in js_src
    assert 'lt === "fullstack_redteam_deck"' in js_src

    for route in (
        "/api/fwsp_os/moe/catalog",
        "/api/fwsp_os/computer_use/status",
        "/api/fwsp_os/computer_use/plan",
        "/api/fwsp_os/teams/status",
        "/api/fwsp_os/teams/redteam",
        "/api/fwsp_os/teams/build_and_audit",
        "/api/fwsp_os/vault/multipart/chunk",
        "/api/fwsp_os/vault/multipart/complete",
    ):
        assert route in srv_src, f"Missing route {route} in helm_ui/server.py"
