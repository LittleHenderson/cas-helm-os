"""Stage 16E + Stage 16D-Ultra Unit & Static-Security Contract Tests:
Verifies Platonic Mileage-Chart, Executable CAS Unpacker, 7.25B->2.78T (13-Brain, 6-Maker) Scaling Law Showcase,
Companion /glass-box/guide card, and live /spec Section 8 proof table
(0 .innerHTML, 0 leaks, 0 legacy TKS, 0 speechSynthesis).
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


    spec_txt = (STATIC_DIR / "spec.html").read_text(encoding="utf-8")
    assert "807562639912" not in spec_txt, "AWS account ID leaked in spec.html"
    assert not re.search(r"\bi-[0-9a-f]{8,17}\b", spec_txt), "EC2 instance ID leaked in spec.html"
    assert "s3://" not in spec_txt, "S3 URI leaked in spec.html"
    assert "eval(" not in spec_txt and "document.write" not in spec_txt and "speechSynthesis" not in spec_txt
    s8_a = spec_txt.index("<!-- SEC8_MASTER_20261221_START -->")
    s8_b = spec_txt.index("<!-- SEC8_MASTER_20261221_END -->")
    s8_txt = spec_txt[s8_a:s8_b]
    assert ".innerHTML" not in s8_txt and "TKS" not in s8_txt

    data_txt = (STATIC_DIR / "stage16_platonic_showcase_data.json").read_text(encoding="utf-8")
    assert "TKS" not in data_txt and "legacy_tks" not in data_txt
    assert "s3://" not in data_txt
    data = json.loads(data_txt)
    assert data["feed_status"].startswith("VERIFIED RECEIPT · Pinned AWS BF16")
    assert len(data["everyday_objects_cas"]) == 3
    assert all(obj["compiler_valid"] is True for obj in data["everyday_objects_cas"])
    assert len(data["scaling_ladder_7b_to_70b"]) == 13
    assert data["frozen_translator"]["zero_retraining_verified"] is True


def test_stage16e_http_endpoint_and_dom_hooks(monkeypatch):
    monkeypatch.setenv("HELM_PUBLIC_MODE", "1")
    client = TestClient(create_app())

    r_api = client.get("/api/glass_box/platonic_showcase")
    assert r_api.status_code == 200
    body = r_api.json()
    assert body["schema"] == "helm.stage16e.platonic_glassbox_showcase/2"
    assert "M1_Qwen3_8B" in body["mileage_charts_64x64"]
    assert "R3_Llama33_70B" in body["mileage_charts_64x64"]
    assert "R7A_Amazon_Ergo_1_1T" in body["mileage_charts_64x64"]
    assert "R8A_Qwen38_2_4T_A95B" in body["mileage_charts_64x64"]
    assert "R8B_Kimi_K3_2_8T" in body["mileage_charts_64x64"]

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

    r_spec = client.get("/spec")
    assert r_spec.status_code == 200
    assert 'id="sec-master-20261221"' in r_spec.text
    assert "2,779,931,834,976" in r_spec.text
    assert "114,573.97:1" in r_spec.text
    assert "live multi-node P99 millisecond serving latency is NOT measured here" in r_spec.text
