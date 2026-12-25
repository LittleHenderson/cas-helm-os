"""Unit & security contracts for HELM Watch-and-Listen Animated Pictorial Storyboards (/spec & /)."""
from __future__ import annotations

import re
from pathlib import Path
from fastapi.testclient import TestClient

import helm_ask_me_concierge as AMC
import helm_public_cloud_app as PCA
from helm_public_cloud_app import app

REPO_ROOT = Path(__file__).resolve().parent.parent
STATIC = REPO_ROOT / "helm_ui" / "static"


def test_visual_story_assets_zero_innerhtml_zero_robot_tts_zero_leaks():
    for fn in ("helm_visual_story.js", "helm_visual_story.css", "spec.js", "helm_home.html", "helm_home.js"):
        txt = (STATIC / fn).read_text(encoding="utf-8")
        assert ".innerHTML" not in txt, f".innerHTML forbidden in {fn}"
        assert "outerHTML" not in txt, f"outerHTML forbidden in {fn}"
        assert "document.write" not in txt, f"document.write forbidden in {fn}"
        assert "eval(" not in txt, f"eval forbidden in {fn}"
        assert "speechSynthesis" not in txt and "SpeechSynthesis" not in txt, f"robot TTS forbidden in {fn}"
        assert "807562639912" not in txt, f"AWS account ID leaked in {fn}"
        assert "s3://" not in txt, f"S3 URI leaked in {fn}"
        assert not re.search(r"\bi-[0-9a-f]{8,17}\b", txt), f"EC2 ID leaked in {fn}"
        if fn.endswith(".html"):
            assert not re.search(r"<script(?![^>]*\bsrc=)", txt, re.IGNORECASE), f"inline script forbidden in {fn}"


def test_all_ten_isabella_narrations_fit_without_clipping():
    js_txt = (STATIC / "helm_visual_story.js").read_text(encoding="utf-8")
    narrs = re.findall(r'id:\s*"([^"]+)"[\s\S]*?narration:\s*"([^"]+)"', js_txt)
    assert len(narrs) == 10, f"Expected 10 animated stories, found {len(narrs)}"
    for sid, text in narrs:
        chunks = AMC.split_wakil_tts_chunks(text, max_chunk_chars=135, max_chunks=3)
        assert len(chunks) == 3, f"{sid} produced {len(chunks)} chunks instead of 3"
        joined = " ".join(chunks)
        assert len(joined) >= len(text) - 12, f"{sid} narration clipped by TTS chunker: {joined!r}"


def test_spec_and_home_serve_visual_theaters_and_collapsed_deep_drawers():
    PCA._RL.reset()
    PCA._INFLIGHT.reset()
    client = TestClient(app)

    r_spec = client.get("/spec")
    assert r_spec.status_code == 200
    assert 'id="sec-what"' in r_spec.text
    assert 'id="specVisualTheater"' in r_spec.text
    assert "/static/helm_visual_story.js" in r_spec.text
    assert "/static/helm_visual_story.css" in r_spec.text
    assert 'class="deep-spec-drawer"' in r_spec.text
    assert 'id="sec-master-20261221"' in r_spec.text
    assert "2,779,931,834,976" in r_spec.text
    assert "114,573.97:1" in r_spec.text
    assert "<!-- SEC8_MASTER_20261221_START -->" in r_spec.text

    r_home = client.get("/", follow_redirects=False)
    assert r_home.status_code == 200
    assert 'id="homeVisualTheater"' in r_home.text
    assert "/static/helm_visual_story.js" in r_home.text
    assert 'class="deep-spec-drawer"' in r_home.text

    r_js = client.get("/static/helm_visual_story.js")
    assert r_js.status_code == 200
    assert "HELMVisualStory" in r_js.text

    r_css = client.get("/static/helm_visual_story.css")
    assert r_css.status_code == 200
    assert ".hvs-master-bar" in r_css.text
