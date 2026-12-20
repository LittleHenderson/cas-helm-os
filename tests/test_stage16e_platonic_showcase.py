"""Stage 16E Unit & Static-Security Contract Tests:
Verifies Platonic Mileage-Chart, Executable CAS Unpacker, 7B->70B Scaling Law Showcase,
and Companion /glass-box/guide card (0 .innerHTML, 0 leaks, 0 legacy TKS, 0 speechSynthesis).
"""
from __future__ import annotations

import json
import re
from pathlib import Path

from fastapi.testclient import TestClient

from helm_ui.server import create_app

REPO_ROOT = Path(__file__).resolve().parents[1]
STATIC_DIR = REPO_ROOT / "helm_ui" / "static"


def test_stage16e_static_security_zero_leaks_and_zero_tks():
    for fname in (
        "helm_platonic_showcase.css",
        "helm_platonic_showcase.js",
        "stage16_platonic_showcase_data.json",
        "helm_glass_box.html",
        "glass_box_guide.html",
        "glass_box_guide.js",
    ):
        txt = (STATIC_DIR / fname).read_text(encoding="utf-8")
        assert ".innerHTML" not in txt, f"innerHTML forbidden in {fname}"
        assert "outerHTML" not in txt, f"outerHTML forbidden in {fname}"
        assert "document.write" not in txt, f"document.write forbidden in {fname}"
        assert "eval(" not in txt, f"eval forbidden in {fname}"
        assert "speechSynthesis" not in txt, f"robot speechSynthesis forbidden in {fname}"
        assert "807562639912" not in txt, f"AWS account ID leaked in {fname}"
        assert not re.search(r"\bi-[0-9a-f]{8,17}\b", txt), f"EC2 instance ID leaked in {fname}"

    data_txt = (STATIC_DIR / "stage16_platonic_showcase_data.json").read_text(encoding="utf-8")
    assert "TKS" not in data_txt and "legacy_tks" not in data_txt
    assert "s3://" not in data_txt
    data = json.loads(data_txt)
    assert data["feed_status"] == "VERIFIED RECEIPT · Pinned AWS BF16"
    assert len(data["everyday_objects_cas"]) == 3
    assert all(obj["compiler_valid"] is True for obj in data["everyday_objects_cas"])
    assert len(data["scaling_ladder_7b_to_70b"]) == 5
    assert data["frozen_translator"]["zero_retraining_verified"] is True


def test_stage16e_http_endpoint_and_dom_hooks(monkeypatch):
    monkeypatch.setenv("HELM_PUBLIC_MODE", "1")
    client = TestClient(create_app())

    r_api = client.get("/api/glass_box/platonic_showcase")
    assert r_api.status_code == 200
    body = r_api.json()
    assert body["schema"] == "helm.stage16e.platonic_glassbox_showcase/1"
    assert "M1_Qwen3_8B" in body["mileage_charts_64x64"]
    assert "R3_Llama33_70B" in body["mileage_charts_64x64"]

    r_gb = client.get("/glass-box")
    assert r_gb.status_code == 200
    assert 'id="btnPlatonicMap"' in r_gb.text
    assert 'data-pane="platonic"' in r_gb.text
    assert 'id="btnPlatFlip"' in r_gb.text
    assert 'id="btnPlatRotate"' in r_gb.text
    assert 'id="btnPlatScale"' in r_gb.text
    assert 'id="platScalingCanvas"' in r_gb.text
    assert "/static/helm_platonic_showcase.js" in r_gb.text

    r_guide = client.get("/glass-box/guide")
    assert r_guide.status_code == 200
    assert 'id="platonicMileageGuideCard"' in r_guide.text
    assert 'id="platonicGuideVoiceBtn"' in r_guide.text
