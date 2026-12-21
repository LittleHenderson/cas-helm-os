"""Contract tests for Stage 17A-17E Standing-Ovation Demos, War-Room, PhD Proofs,
3D Neural-Coordinate Atlas, Upgraded Ask Me About Me (2.78T + Auto-Explainer), and Glass-Box Guide.
"""
from __future__ import annotations

from pathlib import Path
from fastapi.testclient import TestClient

import helm_ask_me_concierge as AMC
import helm_stage17_engine as S17
import helm_ui.server as SRV

STATIC = Path(__file__).resolve().parent.parent / "helm_ui" / "static"


def _client() -> TestClient:
    return TestClient(SRV.create_app())


def test_stage17_manifest_and_250_probe_tree():
    m = S17.get_stage17_manifest()
    assert m["ok"] is True
    assert "2.78T" in m["scale_headline"]
    assert "312/312" in m["scale_headline"]
    assert "Isabella" in m["voice_lock"]
    assert m["noetic_250_manifest"]["total_domains"] == 6
    assert m["noetic_250_manifest"]["total_sops"] == 16
    assert m["noetic_250_manifest"]["total_probes"] == 250
    assert len(m["phd_proofs"]["skeptic_defense_cards"]) == 6


def test_stage17e_closed_api_never_fabricates_neuron_indices():
    res = S17.run_live_scan_schematic(
        prompt="What are the greatest benefits and catastrophic dangers of autonomous surgical robots?",
        selected_models=["deepseek-v32-api"],
        bedrock_call_fn=None,
    )
    assert res["ok"] is True
    assert res["permanent_weight_edits"] == 0
    assert res["nt2_shield_overlap"] == "0/70,823"
    dome = res["results"][0]
    assert dome["mode"] == "CLOSED_API_BEHAVIORAL_DOME"
    assert dome["weight_access"] == 0
    assert dome["fabricated_neuron_indices"] == 0
    assert "cjt_transistors_top" not in dome
    assert len(dome["cmb_40cell_bank"]) == 40
    assert "state_lacunarity" in dome["five_probe_lacunarity"]


def test_stage17_routes_auth_and_deep_links():
    c = _client()
    for route in ("/glass-box/war-room", "/glass-box/proofs", "/glass-box/atlas", "/glass-box/guide"):
        r = c.get(route)
        assert r.status_code == 200, f"Route {route} failed: {r.status_code}"

    rm = c.get("/api/glass_box/stage17/manifest")
    assert rm.status_code == 200
    assert rm.json()["ok"] is True

    # Raw unauthenticated POST MUST fail closed with 401 (0 LW-AUTH-MISSING)
    r_unauth = c.post("/api/glass_box/live_scan_schematic", json={"prompt": "test"})
    assert r_unauth.status_code == 401

    # Valid visitor HMAC token succeeds
    tok = AMC.issue_visitor_session_token()
    r_ok = c.post(
        "/api/glass_box/live_scan_schematic",
        headers={"X-HELM-Concierge-Token": tok},
        json={"prompt": "Explain safe surgical robot guardrails.", "selected_models": ["deepseek-v32-api"]},
    )
    assert r_ok.status_code == 200
    body = r_ok.json()
    assert body["ok"] is True
    assert body["permanent_weight_edits"] == 0


def test_ask_me_knows_28t_and_stage17_and_isabella():
    kb = AMC.HELM_SELF_KNOWLEDGE
    for needle in (
        "Isabella",
        "2,779,931,834,976",
        "114,573.97:1",
        "312/312",
        "0.950775",
        "0.984706",
        "/glass-box/war-room",
        "/glass-box/proofs",
        "/glass-box/atlas",
        "0.716373",
        "0.050375",
    ):
        assert needle in kb, f"Missing {needle} in HELM_SELF_KNOWLEDGE"
    for tab in ("platonic", "warroom", "proofs", "atlas3d"):
        assert tab in AMC.ALLOWED_GB_TABS


def test_stage17_frontend_zero_html_sinks_and_zero_leaks():
    for fname in (
        "helm_stage17_demos.js",
        "helm_stage17e_atlas_pdf.js",
        "helm_ask_me.js",
        "glass_box_guide.js",
        "helm_glass_box.html",
        "glass_box_guide.html",
    ):
        txt = (STATIC / fname).read_text(encoding="utf-8")
        assert "807562639912" not in txt, f"AWS account leak in {fname}"
        assert "i-07ad11d915d8d3d95" not in txt, f"EC2 ID leak in {fname}"
        if fname.endswith(".js"):
            assert ".innerHTML" not in txt, f"innerHTML sink in {fname}"
            assert ".outerHTML" not in txt, f"outerHTML sink in {fname}"
            assert "insertAdjacentHTML" not in txt, f"insertAdjacentHTML sink in {fname}"
