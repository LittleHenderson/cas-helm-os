"""Stage A Reconciliation & Zero-Prompt-Engineering Regression Suite."""
from __future__ import annotations

import importlib
from pathlib import Path

from fastapi.testclient import TestClient


def test_stage_a_css_click_isolation_guard():
    import helm_cognitive_os_loop as cog

    dirty = ".pill { border: none !important; opacity: 1 !important; pointer-events: auto !important; }"
    cleaned = cog._repair_and_expand_os_ui_css(dirty, "make pills borderless")
    assert "#stageShell:not(.open), #stageShell:not(.open) * { pointer-events: none !important; visibility: hidden !important; }" in cleaned
    assert "#v5eModal:not(.open), #v5eModal:not(.open) * { pointer-events: none !important; }" in cleaned


def test_stage_a_cube_osc_lower_self_async_and_recall_work_after_circuit_import(tmp_path: Path):
    import helm_cube_osc as HCO
    import helm_cognitive_os_loop as cog

    saved_plain = set(HCO.PLAIN_INTENTS)
    try:
        importlib.import_module("helm_cas_circuit")
        HCO.PLAIN_INTENTS.clear()
        loop = cog.HelmCognitiveOSLoop(tmp_path)
        assert loop._cube_osc is not None
        loop.attach_cube_proposer(
            lambda line, **kw: "orion | language | rust | -"
            if "orion" in line.lower() else "NONE"
        )
        enq = loop.enqueue_cube_osc_turn(
            turn_id=7,
            text="Orion language is Rust.",
            intent="chat",
            tier="lower_self",
            provider_id="qwen3_8b_bf16_grade1",
        )
        assert enq["enqueued"] is True
        loop.drain_cube_osc_queue(timeout_s=5.0)
        rec = loop.recall_cube_osc_context("What language does Orion use?", tier="lower_self")
        assert rec["hit"] is True
        assert "rust" in rec["context_line"].lower()
    finally:
        HCO.PLAIN_INTENTS |= saved_plain


def test_stage_a_owner_endpoint_and_cjt_honest_metadata(monkeypatch):
    import helm_live_organ_governance as HLOG
    import helm_public_cloud_app as HPCA

    g = HLOG.run_pre_delivery_cjt_guard(
        user_text="How are you doing today?",
        draft_reply="Clear natural reply.",
        cas_audit={"unity_eye_status": "GATE_PASS"},
        web_grounded=False,
    )
    assert g["guard_flags_active"] == [
        "7.3.8:STUTTER_OR_LOOP_WHISPER",
        "5.1.3.2:UNVERIFIED_LINK_OR_PHANTOM_ACTION",
    ]
    assert g["flag_1_3_policy"] == "parts_not_orders_non_destructive_unity_eye_notes"

    monkeypatch.setenv("HELM_OWNER_APPROVAL_TOKEN", "stage-a-test-secret-token")
    app = HPCA.build_public_app()
    client = TestClient(app)
    r_anon = client.get("/api/fwsp_os/owner")
    assert r_anon.status_code == 200
    assert r_anon.json() == {"ok": True, "owner": False, "unfettered_access": False, "sign_in_removed": True, "can_sign_in": False}

    r_ok = client.get("/api/fwsp_os/owner", headers={"X-HELM-Owner-Token": "stage-a-test-secret-token"})
    assert r_ok.status_code == 200
    assert r_ok.json() == {"ok": True, "owner": True, "unfettered_access": False, "sign_in_removed": True, "can_sign_in": False}


def test_stage_a_frontier_council_seats_and_license_gate():
    import helm_higher_self_bridge as HSB

    st = HSB.get_senior_council_status()
    seat_ids = {s["id"] for s in st["seats"]}
    for expected in ("qwen3_235b", "kimi_k3", "amazon_ergo", "glm_5", "deepseek_v4", "qwen38_max", "helm_4b_bf16"):
        assert expected in seat_ids

    assert HSB.check_teacher_distillation_license("glm_5")["allowed"] is True
    assert HSB.check_teacher_distillation_license("qwen3_235b")["allowed"] is True
    assert HSB.check_teacher_distillation_license("deepseek_v4")["allowed"] is True
    assert HSB.check_teacher_distillation_license("amazon_ergo")["allowed"] is True

    for restricted in ("kimi_k3", "qwen38_max", "qwen4_max"):
        assert HSB.check_teacher_distillation_license(restricted)["allowed"] is False
        receipt = HSB.check_teacher_distillation_license(restricted, explicit_owner_license_clearance=True)
        assert receipt["allowed"] is False and receipt["authorizes_hosted_training"] is False
    assert not HSB.check_teacher_distillation_license("amazon_ergo")["authorizes_hosted_training"]
    assert HSB.check_teacher_distillation_license("unknown_model_xyz")["allowed"] is False


def test_stage_a_helm_os_zero_innerhtml_and_click_isolation_html():
    repo_root = Path(__file__).resolve().parents[1]
    js_txt = (repo_root / "helm_ui" / "static" / "helm_os.js").read_text(encoding="utf-8")
    html_txt = (repo_root / "helm_ui" / "static" / "helm_os.html").read_text(encoding="utf-8")
    assert ".innerHTML" not in js_txt
    assert "Owner sign-in" not in js_txt
    assert "HELM TILLER · PRISM BROWSER" in js_txt
    # Diagnostics cannot confirm chat. Both paths still use the owner-aware, uncached helper.
    assert js_txt.count('panelJson("/api/studio/cognitive_organs"') == 1
    probe = js_txt.split("async function probeConnection(", 1)[1].split("connection.onclick", 1)[0]
    assert 'panelJson("/api/fwsp_os/opt1_status"' in probe
    assert "cognitive_organs" not in probe
    assert "result.worker_ready === true" in probe and "result.chat_ready === true" in probe
    assert "lastVerifiedReply && result.chat_verified === true" in probe
    helper = js_txt.split("async function panelJson(", 1)[1].split("function closeNeuralShelf", 1)[0]
    assert 'fetch(api(path)' in helper
    assert 'cache: "no-store"' in helper
    assert "headers: withOwner(options.headers || {})" in helper
    assert "signal: controller.signal" in helper
    assert "!r.ok" in helper and "data.ok === false" in helper
    assert "#stageShell:not(.open),#stageShell:not(.open) *{pointer-events:none !important;visibility:hidden !important}" in html_txt
