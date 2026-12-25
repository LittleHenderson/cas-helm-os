"""Unit & security contracts for HELM 15 Frontier-Science Animated Storyboards & Instant Isabella MP3s."""
from __future__ import annotations

import json
import re
from pathlib import Path
from fastapi.testclient import TestClient

import helm_public_cloud_app as PCA
from helm_public_cloud_app import app

REPO_ROOT = Path(__file__).resolve().parent.parent
STATIC = REPO_ROOT / "helm_ui" / "static"
AUDIO_DIR = STATIC / "story_audio"

EXPECTED_STORY_IDS = [
    "fwsp_neural_storage",
    "nested_ai_108_moe",
    "hidden_state_reading",
    "quiet_slot_surgery",
    "drs_self_healing",
    "cas_pcba_dynamics",
    "platonic_scaling",
    "unity_eye_v4",
    "os_vs_chatbot",
    "h4_router",
    "protected_rewrite",
    "arm_c_surgery",
    "five_organ_symphony",
    "memory_passport",
    "honest_limits",
]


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


def test_all_15_frontier_stories_have_prerendered_instant_isabella_mp3s():
    js_txt = (STATIC / "helm_visual_story.js").read_text(encoding="utf-8")
    ids = re.findall(r'id:\s*"([^"]+)"', js_txt)
    assert ids == EXPECTED_STORY_IDS, f"Story IDs mismatch: {ids}"
    assert "/static/story_audio/" in js_txt
    assert "/api/ask_me_about_me/speak" not in js_txt, "Storyboards must use instant static MP3s, not 11s live CPU synth!"

    manifest = json.loads((AUDIO_DIR / "story_audio_manifest.json").read_text(encoding="utf-8"))
    assert manifest.get("voice") == "bf_isabella"
    for sid in EXPECTED_STORY_IDS:
        mp3 = AUDIO_DIR / f"{sid}.mp3"
        assert mp3.exists(), f"Missing pre-rendered Isabella MP3: {mp3}"
        raw = mp3.read_bytes()
        assert len(raw) >= 20_000, f"MP3 too small ({len(raw)} B): {mp3}"
        assert raw[:3] == b"ID3" or (raw[0] == 0xFF and (raw[1] & 0xE0) == 0xE0), f"Invalid MP3 header: {mp3}"
        assert sid in manifest["clips"]


def test_spec_home_and_instant_mp3_routes_serve_200():
    PCA._RL.reset()
    PCA._INFLIGHT.reset()
    client = TestClient(app)

    r_spec = client.get("/spec")
    assert r_spec.status_code == 200
    assert 'id="sec-what"' in r_spec.text
    assert 'id="specVisualTheater"' in r_spec.text
    assert "/static/helm_visual_story.js" in r_spec.text
    assert 'class="deep-spec-drawer"' in r_spec.text
    assert 'id="sec-master-20261221"' in r_spec.text
    assert "2,779,931,834,976" in r_spec.text
    assert "114,573.97:1" in r_spec.text

    r_home = client.get("/", follow_redirects=False)
    assert r_home.status_code == 200
    assert 'id="homeVisualTheater"' in r_home.text
    assert "/static/helm_visual_story.js" in r_home.text

    for sid in ("fwsp_neural_storage", "nested_ai_108_moe", "hidden_state_reading", "drs_self_healing"):
        r_mp3 = client.get(f"/static/story_audio/{sid}.mp3")
        assert r_mp3.status_code == 200
        assert len(r_mp3.content) >= 20_000


def test_all_15_storyboards_have_live_demo_links_and_return_pill():
    js_txt = (STATIC / "helm_visual_story.js").read_text(encoding="utf-8")
    labels = re.findall(r'demoLabel:\s*"([^"]+)"', js_txt)
    paths = re.findall(r'demoPath:\s*"([^"]+)"', js_txt)
    assert len(labels) == 15, f"Expected 15 demoLabel entries, got {len(labels)}"
    assert len(paths) == 15, f"Expected 15 demoPath entries, got {len(paths)}"
    for dp in paths:
        assert dp.startswith(("/glass-box", "/os")), f"Unexpected demoPath: {dp}"

    gb_js = (STATIC / "helm_glass_box.js").read_text(encoding="utf-8")
    assert "initStoryDeepLinkAndReturnPill" in gb_js
    assert "helmStoryReturnPill" in gb_js
    assert ".innerHTML" not in gb_js

    os_js = (STATIC / "helm_os.js").read_text(encoding="utf-8")
    assert "initOsStoryReturnPill" in os_js
    assert "helmStoryReturnPill" in os_js
    assert ".innerHTML" not in os_js


def test_all_15_storyboards_include_individual_enterprise_and_researcher_scenarios():
    js_txt = (STATIC / "helm_visual_story.js").read_text(encoding="utf-8")
    assert len(re.findall(r'useIndividual:\s*"[^"]+"', js_txt)) == 15
    assert len(re.findall(r'useEnterprise:\s*"[^"]+"', js_txt)) == 15
    assert len(re.findall(r'useResearcher:\s*"[^"]+"', js_txt)) == 15
