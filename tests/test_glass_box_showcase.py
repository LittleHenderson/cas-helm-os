"""HELM Phase 4 Live Glass-Box Showcase & 5-Step Dual-Codec FWSP Lifecycle Tests.

Verifies:
  1. Pure-NumPy PNG decoder + real Unity Eye v3 11-crop concert inspection.
  2. Live ephemeral FWSP v2.1 (gf256_mds + 2-row erasure heal) & FWSP O4 (gf257_wht) roundtrips.
  3. Full 5-Step Live-App FWSP Lifecycle on actual deployed helm_glass_box.{html,css,js}
     across BOTH gf256_mds AND gf257_wht: pack -> cold recall (0-byte diff) -> live organ
     wiring -> save state & collapse (delete_asset_fwsp_o4, absent_after_rollback=True,
     0.0 residual) -> cold re-open (0-byte diff for both app & state).
  4. Live read-only DRS 7-lock fail-closed dry-audit sandbox (0 live prod GPU edits).
  5. Live WideRecipeBook exact-Fraction drivetrain, unit conversions, density refusal, & feasibility.
  6. Live 108-Specialist Nested MoE k=1 routing with clickable neural:// addresses.
  7. Live 40-Element Noetic Fractal 40x40 composition & FractalBlindSpotMeter exact lacunarity.
  8. Live CubeOsc 2-of-3 relational consensus & 0-write small-talk guard.
  9. Live Pre-Delivery CJT Guard (7.3.8 / 1.3 / 5.1.3.2) & CreativityDial + Law 2 (1/1).
 10. HTTP API routes (/glass-box, /glass-box/fwsp-recalled/{codec}, /api/glass_box/*),
     strict honesty labels, 0 .innerHTML, 0 external CDNs, 0 eval/subprocess in showcase module.
"""
from __future__ import annotations

import base64
import hashlib
import re
import struct
import zlib
from pathlib import Path

import numpy as np
import pytest
from fastapi.testclient import TestClient

import helm_glass_box_showcase as GBS
from helm_ui.server import create_app

REPO_ROOT = Path(__file__).resolve().parent.parent
STATIC_DIR = REPO_ROOT / "helm_ui" / "static"


def _make_test_png_bytes(width: int, height: int, fill_rgb: tuple[int, int, int]) -> bytes:
    """Build a valid 8-bit RGB PNG using pure stdlib zlib/struct (zero Pillow dependency)."""
    r, g, b = fill_rgb
    raw_rows = bytearray()
    for y in range(height):
        raw_rows.append(0)  # Filter type 0 (None)
        for x in range(width):
            rr = (r + (x * 3) % 40) & 0xFF
            gg = (g + (y * 2) % 40) & 0xFF
            bb = (b + ((x + y) % 35)) & 0xFF
            raw_rows.extend((rr, gg, bb))

    def _chunk(ctype: bytes, payload: bytes) -> bytes:
        crc = zlib.crc32(ctype + payload) & 0xFFFFFFFF
        return struct.pack(">I", len(payload)) + ctype + payload + struct.pack(">I", crc)

    ihdr = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
    idat = zlib.compress(bytes(raw_rows))
    return b"\x89PNG\r\n\x1a\n" + _chunk(b"IHDR", ihdr) + _chunk(b"IDAT", idat) + _chunk(b"IEND", b"")


def test_static_security_zero_innerhtml_and_zero_cdn():
    html = (STATIC_DIR / "helm_glass_box.html").read_text(encoding="utf-8")
    css = (STATIC_DIR / "helm_glass_box.css").read_text(encoding="utf-8")
    js = (STATIC_DIR / "helm_glass_box.js").read_text(encoding="utf-8")
    py_src = (REPO_ROOT / "helm_glass_box_showcase.py").read_text(encoding="utf-8")

    assert ".innerHTML" not in js
    assert ".innerHTML" not in html
    assert "outerHTML" not in js
    assert "document.write" not in js
    assert "eval(" not in js
    assert "<script>" not in html  # CSP script-src 'self' compliance
    assert "https://cdn" not in (html + css + js).lower()
    assert "unpkg.com" not in (html + css + js).lower()
    assert "subprocess" not in py_src
    assert "boto3" not in py_src


def test_png_decoder_and_unity_eye_v3_concert():
    p0 = _make_test_png_bytes(160, 90, (40, 110, 180))
    p1 = _make_test_png_bytes(160, 90, (90, 150, 210))
    rgb0 = GBS.decode_png_to_rgb_uint8(p0)
    assert rgb0.shape == (90, 160, 3)
    assert rgb0.dtype == np.uint8

    b64_0 = "data:image/png;base64," + base64.b64encode(p0).decode("ascii")
    b64_1 = "data:image/png;base64," + base64.b64encode(p1).decode("ascii")
    res = GBS.inspect_unity_eye_frame(b64_0, b64_1)
    assert res["ok"] is True
    assert res["feed_status"] == "LIVE"
    assert res["frames"]["total_concert_crops"] == 11
    assert res["frames"]["t0_sha256"] == hashlib.sha256(p0).hexdigest()
    assert res["frames"]["t1_sha256"] == hashlib.sha256(p1).hexdigest()
    assert res["d3_dock_edges"]["richest_border"] in ("top", "bottom", "left", "right")
    assert res["d4_canvas_motion"]["motion_alive"] is True
    assert res["dinov2_gpu_head"]["feed_status"] == "VERIFIED RECEIPT"


def test_fwsp_showcase_roundtrip_both_codecs():
    sample_state = {"gearStr": "44/16", "speed": 1.25, "wind": 0.7, "sunElev": 0.24}
    for mode in ("gf256_mds", "gf257_wht"):
        res = GBS.run_fwsp_showcase_roundtrip(sample_state, codec_mode=mode, test_erasure_heal=(mode == "gf256_mds"))
        assert res["ok"] is True
        assert res["feed_status"] == "LIVE"
        assert res["digest_match"] is True
        assert res["input_sha256"] == res["recalled_sha256"]
        assert res["ephemeral_global_vault_untouched"] is True
        assert res["neural_uri"].startswith(f"neural://glass_box/{mode}/")
        assert res["anti_plaintext_audit"].get("plaintext_leaked") is False
        if mode == "gf256_mds":
            assert isinstance(res["erasure_heal"], dict)
            assert res["erasure_heal"].get("healed") is True or res["erasure_heal"].get("ok") is True


def test_full_5_step_app_fwsp_lifecycle_both_codecs():
    res = GBS.run_full_app_fwsp_lifecycle(
        STATIC_DIR,
        session_state={"gearStr": "52/13", "speed": 1.85, "wind": 1.1, "atmosphere": "twilight", "camera": "drivetrain"},
    )
    assert res["ok"] is True
    assert res["feed_status"] == "LIVE"
    assert res["both_codecs_5_steps_passed"] is True

    for mode in ("gf256_mds", "gf257_wht"):
        c = res["codecs"][mode]
        assert c["all_5_steps_passed"] is True
        assert c["step2_cold_recall"]["byte_diff"] == 0
        assert c["step2_cold_recall"]["digest_match"] is True
        assert all(c["step2_cold_recall"]["per_file_exact"].values())
        assert c["step3_live_organ_wiring"]["inner_html_occurrences"] == 0
        assert c["step3_live_organ_wiring"]["live_organ_endpoint_count"] >= 8
        assert c["step4_save_and_collapse"]["absent_after_rollback"] is True
        assert c["step4_save_and_collapse"]["max_post_erasure_residual"] == 0.0
        assert c["step4_save_and_collapse"]["remaining_asset_count"] == 0
        assert c["step5_cold_reopen"]["app_exact_match"] is True
        assert c["step5_cold_reopen"]["state_exact_match"] is True


def test_drs_7_lock_dry_audit_scenarios():
    for bad_sc in ("live_prod_gpu", "cpu_quant", "under_3_strikes", "bedrock_rule5", "over_cost_cap", "regression_veto"):
        res = GBS.run_drs_dry_audit(bad_sc)
        assert res["ok"] is True
        assert res["feed_status"] == "LIVE"
        assert res["permanent_v2_gpu_mutated"] is False
        assert res["final_verdict"] == "BLOCKED_OR_VETOED_FAIL_CLOSED"

    ok_res = GBS.run_drs_dry_audit("verified_case8_pass")
    assert ok_res["ok"] is True
    assert ok_res["permanent_v2_gpu_mutated"] is False
    assert ok_res["final_verdict"] == "STAGED_PENDING_OWNER_REVIEW"


def test_wide_recipe_exact_and_density_refusal():
    drv = GBS.evaluate_wide_recipe_showcase(mode="drivetrain", chainring=44, cog=16, cadence_rpm=80)
    assert drv["ok"] is True
    assert drv["exact"]["gear_ratio"] == "11/4"
    assert drv["exact"]["wheel_rpm"] == "220"

    refuse = GBS.evaluate_wide_recipe_showcase(mode="unit_or_recipe", text="Add 250 mL of water and 100 g of salt")
    assert refuse["ok"] is True
    assert refuse["feed_status"] == "LIVE"
    assert refuse["result"].get("refused") or refuse["result"].get("status") != "SOLVED" or "density" in str(refuse["result"]).lower() or "mismatch" in str(refuse["result"]).lower() or "undetermined" in str(refuse["result"]).lower()

    feas = GBS.evaluate_wide_recipe_showcase(mode="feasibility", scope=3, specificity=3, speed=3, resources=4)
    assert feas["ok"] is True
    assert feas["feed_status"] == "LIVE"


def test_fractal_cube_osc_moe_and_cjt_guard():
    fr = GBS.evaluate_fractal_radar("1:4:7", "B")
    assert fr["ok"] is True
    assert set(fr["worlds_40"].keys()) == {"A", "B", "C", "D"}
    assert len(fr["worlds_40"]["B"]) == 10
    assert "/" in fr["blind_spot_meter"]["lacunarity_exact"]

    sm = GBS.run_cube_osc_demo(action="observe", fact_text="hey how is it going")
    assert sm["result"]["writes"] == 0
    assert sm["result"]["small_talk_skipped"] is True

    sh = GBS.run_cube_osc_demo(action="common", entity_a="pelican", entity_b="glassbox")
    assert sh["ok"] is True
    assert "drivetrain" in str(sh["result"])

    moe = GBS.route_moe_showcase("Fix 390px phone flexbox layout overflow")
    assert moe["ok"] is True
    assert moe["selected_neural_uri"].startswith("neural://nested_moe/")

    cjt = GBS.run_cjt_guard_and_dial(
        preset="surgical",
        user_text="Make the border cyan",
        draft_reply="I updated your UI border! See https://fake-unverified.example/x",
        action_executed=False,
    )
    assert cjt["ok"] is True
    assert cjt["cjt_bank_law2"]["beta_eval"] == "1/1"
    assert cjt["creativity_dial"]["preset"] == "surgical"


def test_http_endpoints_and_fwsp_recalled_live_serving(monkeypatch):
    monkeypatch.setenv("HELM_PUBLIC_MODE", "1")
    app = create_app()
    client = TestClient(app)

    r_page = client.get("/glass-box")
    assert r_page.status_code == 200
    assert "HELM OS · Live Glass-Box Showcase" in r_page.text
    assert "Content-Security-Policy" in r_page.headers

    # Serve directly out of BOTH FWSP v2.1 (gf256_mds) and FWSP O4 (gf257_wht)
    for mode in ("gf256_mds", "gf257_wht"):
        r_rec = client.get(f"/glass-box/fwsp-recalled/{mode}")
        assert r_rec.status_code == 200
        assert r_rec.headers.get("X-HELM-FWSP-Codec") == mode
        assert r_rec.headers.get("X-HELM-FWSP-Byte-Diff") == "0"
        assert r_rec.headers.get("X-HELM-FWSP-Neural-URI", "").startswith(f"neural://glass_box_app/{mode}/")
        assert "HELM OS · Live Glass-Box Showcase" in r_rec.text

    r_tel = client.get("/api/glass_box/telemetry")
    assert r_tel.status_code == 200
    td = r_tel.json()
    assert td["ok"] is True
    assert td["gpu_sentinel"]["feed_status"] == "SIMULATED / STANDBY"
    assert td["nested_moe"]["total_specialists"] == 108

    # Live stateful save -> collapse -> reopen cycle via HTTP
    r_save = client.post("/api/glass_box/lifecycle/state", json={"action": "save", "state": {"gearStr": "52/13", "speed": 2.0}})
    assert r_save.status_code == 200
    assert r_save.json()["ok"] is True
    saved_sha = r_save.json()["state_sha256"]

    r_col = client.post("/api/glass_box/lifecycle/state", json={"action": "collapse"})
    assert r_col.status_code == 200
    cd = r_col.json()
    assert cd["banks"]["gf256_mds"]["absent_after_rollback"] is True
    assert cd["banks"]["gf257_wht"]["absent_after_rollback"] is True

    r_re = client.post("/api/glass_box/lifecycle/state", json={"action": "reopen"})
    assert r_re.status_code == 200
    rd = r_re.json()
    assert rd["ok"] is True
    assert rd["state_sha256"] == saved_sha
    assert rd["state"]["gearStr"] == "52/13"
    assert rd["banks"]["gf256_mds"]["byte_diff"] == 0
    assert rd["banks"]["gf257_wht"]["byte_diff"] == 0

    # Full 5-step dual-codec lifecycle HTTP endpoint
    r_lc = client.post("/api/glass_box/lifecycle/run", json={"session_state": {"gearStr": "34/18", "speed": 0.9}})
    assert r_lc.status_code == 200
    assert r_lc.json()["both_codecs_5_steps_passed"] is True


def test_glass_box_companion_guide_route_and_assets(monkeypatch):
    """Verify /glass-box/guide serves CSP-hardened companion guide with 0 leaks, 0 innerHTML, and all 15 video/tour assets."""
    monkeypatch.setenv("HELM_PUBLIC_MODE", "1")

    static_dir = Path(__file__).resolve().parents[1] / "helm_ui" / "static"
    for fname in ("glass_box_guide.html", "glass_box_guide_extra.css", "glass_box_guide.js"):
        txt = (static_dir / fname).read_text(encoding="utf-8")
        assert ".innerHTML" not in txt, f"innerHTML forbidden in {fname}"
        assert "807562639912" not in txt, f"AWS account ID leaked in {fname}"
        assert not re.search(r"\bi-[0-9a-f]{8,17}\b", txt), f"EC2 instance ID leaked in {fname}"
        if fname.endswith(".html"):
            assert not re.search(r"<script(?![^>]*\bsrc=)", txt, re.I), f"Inline script forbidden in {fname}"
            assert "https://" not in txt, f"External CDN/URL forbidden in {fname}"

    media_dir = static_dir / "glass_box_guide"
    expected_assets = [
        "hero.jpg", "xray.jpg", "fwsp_lab.jpg", "fwsp_lifecycle.jpg",
        "unity_eye.jpg", "drs_airbag.jpg", "wide_recipe.jpg", "moe_108.jpg",
        "fractal_40.jpg", "cube_cjt.jpg", "receipts_vault.jpg", "phone_hero.jpg",
        "unity_eye_v4_1x1.jpg", "defect_moe_4of4.jpg", "continuum_5band.jpg", "stage13_batch1.jpg",
        "pelican-poster.jpg", "pelican-tour.webm", "pelican-tour.mp4",
        "pelican-narration.ogg", "pelican-narration.m4a", "pelican-narration-manifest.json",
    ]
    is_lantern_code_snapshot = str(static_dir.resolve()).startswith("/tmp/lantern_src")
    for asset in expected_assets:
        if is_lantern_code_snapshot and asset.endswith((".jpg", ".mp4")):
            continue
        p = media_dir / asset
        assert p.is_file() and p.stat().st_size > 1000, f"Missing companion media asset: {asset}"

    client = TestClient(create_app())
    r_guide = client.get("/glass-box/guide")
    assert r_guide.status_code == 200
    assert "Content-Security-Policy" in r_guide.headers
    assert "Glass-Box Pelican Guide" in r_guide.text
    assert "The whole story" in r_guide.text
    assert "1:1 Technical Term" in r_guide.text
    assert "/static/glass_box_guide/pelican-tour.webm" in r_guide.text
    assert "/static/glass_box_guide/pelican-tour.mp4" in r_guide.text
    assert "/static/glass_box_guide/pelican-narration.ogg" in r_guide.text
    assert 'id="voiceToggle"' in r_guide.text
    assert 'id="videoSoundToggle"' in r_guide.text
    assert 'id="narrationAudio"' in r_guide.text
    assert 'id="tourVideo"' in r_guide.text
    assert "speechSynthesis" not in r_guide.text

    r_man = client.get("/static/glass_box_guide/pelican-narration-manifest.json")
    assert r_man.status_code == 200
    man = r_man.json()
    assert man["voice_id"] == "bf_isabella"
    assert man["sample_rate_hz"] == 48000
    assert "Kokoro-82M" in str(man.get("voice_engine") or "")
    assert len(man["steps"]) == 16

    r_gb = client.get("/glass-box")
    assert r_gb.status_code == 200
    assert 'href="/glass-box/guide"' in r_gb.text

    http_assets = ("pelican-tour.webm", "pelican-narration.ogg", "pelican-narration.m4a") if is_lantern_code_snapshot else ("pelican-poster.jpg", "pelican-tour.webm", "pelican-tour.mp4", "pelican-narration.ogg", "pelican-narration.m4a", "hero.jpg", "phone_hero.jpg")
    for asset in http_assets:
        r_m = client.get(f"/static/glass_box_guide/{asset}")
        assert r_m.status_code == 200
        assert len(r_m.content) > 1000


def test_ux_fwsp_codec_switch_clear_and_8k_synthetic_shelf_disclosure(monkeypatch):
    import helm_always_on_option1 as option1

    # (a) Glass-Box JS attaches #fwspCodecSel change listener clearing prior #fwspOutput/#fwspUriWrap/#fwspDetail
    gb_js = (STATIC_DIR / "helm_glass_box.js").read_text(encoding="utf-8")
    assert 'document.getElementById("fwspCodecSel")' in gb_js
    assert 'fwspCodecSel.addEventListener("change"' in gb_js
    assert "Prior output cleared on codec switch" in gb_js
    assert "state.lastFwspResult = null;" in gb_js

    # (b) helm_apps.js surfaces card-level synthetic proof disclosure before selection (0 innerHTML)
    apps_js = (STATIC_DIR / "helm_apps.js").read_text(encoding="utf-8")
    assert ".innerHTML" not in apps_js
    assert 'String(item.badge || "").toUpperCase().includes("SYNTHETIC")' in apps_js
    assert '"Synthetic proof data · 0 video frames · "' in apps_js

    # (c) /api/fwsp_os/neural_shelf tags all 3 synthetic 8K proof items as SYNTHETIC PROOF DATA
    proof_ids = [
        "vault_s3_movies_videos_helm_cosmos_8k_gf256_proof_mp4_24d85cf4",
        "vault_s3_movies_videos_helm_nebula_8k_proof_mp4_1155c7f2",
        "vault_s3_movies_videos_helm_nebula_8k_lossless_proof_mp4_1155c7f2",
    ]
    fake_items = [
        {"item_id": pid, "title": pid, "folder": "/Movies & Videos", "sha256": "deadbeef1234"}
        for pid in proof_ids
    ] + [
        {"item_id": "vault_s3_movies_videos_real_clip_9999", "title": "Real Clip", "folder": "/Movies & Videos", "sha256": "cafebabe5678"}
    ]

    def _fake_post(self, url, token, payload, **kwargs):
        if payload.get("action") == "vault_list_all":
            return {"ok": True, "items": fake_items}
        return {"ok": False}

    monkeypatch.setenv("HELM_PUBLIC_MODE", "0")
    monkeypatch.setenv("HELM_OPT1_GPU_GATEWAY_URL", "https://mock-gw.invalid")
    monkeypatch.setenv("HELM_OPT1_GPU_GATEWAY_TOKEN", "simulated")
    monkeypatch.setattr(option1.Option1AlwaysOnOrchestrator, "_post_json", _fake_post)

    with TestClient(create_app()) as client:
        r = client.get("/api/fwsp_os/neural_shelf")
    assert r.status_code == 200
    body = r.json()
    assert body["ok"] is True
    media_cat = next(c for c in body["categories"] if c["id"] == "movies_music_voices")
    by_iid = {it.get("item_id"): it for it in media_cat["items"] if it.get("item_id")}
    for pid in proof_ids:
        assert pid in by_iid, f"Missing synthetic proof item {pid} in neural_shelf"
        assert by_iid[pid]["badge"] == "SYNTHETIC PROOF DATA"
        assert "0 video frames" in by_iid[pid]["subtitle"]
    assert by_iid["vault_s3_movies_videos_real_clip_9999"]["badge"] == "VAULT MEDIA"


def test_atlas_t1_live_answer_and_trace_contract_and_zero_fabrication(monkeypatch):
    """#235: T1 Live 24/7 Qwen3-8B returns both observed answer + read-only trace when available,
    fails honestly with 0 fabricated text when unavailable/disabled, and labels T3 as recorded trace only."""
    import helm_always_on_option1 as option1
    import helm_ask_me_concierge as AMC
    import helm_stage17_engine as S17

    fake_raw_trace = {
        "ok": True,
        "topic": {
            "n_layers": 36,
            "trace_elapsed_ms": 84.27,
            "cjt_transistors_top": [{"id": "CJT_L4_N1024", "layer": 4, "neuron_idx": 1024, "z_score": 12.5}],
            "cdab_diff_amps_top": [{"id": "CDAB_L7_H19", "layer": 7, "head_pos": 19, "head_neg": 6, "diff_gain": 14.2}],
            "cas_resistors_per_floor": [],
            "copper_traces_top64": [],
            "csb_safety_fuses": {"CSB_A3_MORAL_HARM_FUSE": {"z": 0.0, "state": "ARMED"}},
            "cmb_40cell_capacitor_bank": {},
            "cmb_charged_cells": [],
            "cmb_lacunarity_gaps": [],
            "ccdl_text": "CCDL_V1_TEST",
        },
    }

    # (a) Both trace + live observed Qwen3-8B answer succeed
    res_both = S17.run_live_scan_schematic(
        prompt="Translate hello to Spanish.",
        selected_models=["qwen3-8b-live"],
        gpu_trace_fn=lambda p, t: fake_raw_trace,
        gpu_answer_fn=lambda p: {
            "ok": True,
            "reply_text": "Hola",
            "active_model_id": "Qwen/Qwen3-8B",
            "brain_backend": "helm_8b_grade1_bf16_live_gpu",
            "decided_by": "helm_8b_grade1_bf16_solo",
            "gen_ms": 860.17,
        },
    )
    assert res_both["ok"] is True
    assert res_both["permanent_weight_edits"] == 0
    b_both = res_both["results"][0]
    assert b_both["mode"] == "OPEN_WEIGHT_3D_LATTICE"
    assert b_both["observed_answer"] == "Hola"
    assert b_both["answer_status"] == "live_observed"
    assert b_both["answer_model_id"] == "Qwen/Qwen3-8B"
    assert b_both["answer_backend"] == "helm_8b_grade1_bf16_live_gpu"
    assert b_both["answer_gen_ms"] == 860.17
    assert len(b_both["cjt_transistors_top"]) == 1

    # (b) Trace succeeds while live answer fails/times out -> honest unavailable, 0 fabricated text
    res_unavail = S17.run_live_scan_schematic(
        prompt="Translate hello to Spanish.",
        selected_models=["qwen3-8b-live"],
        gpu_trace_fn=lambda p, t: fake_raw_trace,
        gpu_answer_fn=lambda p: {"ok": False, "error": "GPU gateway timed out."},
    )
    b_unavail = res_unavail["results"][0]
    assert b_unavail["mode"] == "OPEN_WEIGHT_3D_LATTICE"
    assert b_unavail["observed_answer"] == ""
    assert b_unavail["answer_status"] == "unavailable"
    assert "timed out" in b_unavail["answer_notice"].lower()

    # (c) Both trace + answer offline on custom prompt -> standby, 0 fabricated coordinates/text
    res_standby = S17.run_live_scan_schematic(
        prompt="Translate hello to Spanish.",
        selected_models=["qwen3-8b-live"],
        gpu_trace_fn=None,
        gpu_answer_fn=None,
    )
    b_sb = res_standby["results"][0]
    assert b_sb["mode"] == "OPEN_WEIGHT_STANDBY"
    assert b_sb["observed_answer"] == ""
    assert b_sb["answer_status"] == "standby_unavailable"

    # (d) Tier 3 recorded board explicitly marked recorded_trace_only with 0 observed_answer
    res_t3 = S17.run_live_scan_schematic(
        prompt="Translate hello to Spanish.",
        selected_models=["qwen3-8b"],
    )
    b_t3 = res_t3["results"][0]
    assert b_t3["observed_answer"] == ""
    assert b_t3["answer_status"] == "recorded_trace_only"

    # (e) Endpoint enforces public-mode HELM_PUBLIC_GPU_TALK_ENABLED fail-closed + lower_self_direct contract
    seen_calls = []

    def _mock_post(self, url, tok, payload, **kwargs):
        seen_calls.append((url, payload, kwargs))
        if url.endswith("/vault_action"):
            return fake_raw_trace
        if url.endswith("/talk"):
            return {
                "ok": True,
                "reply_text": "4",
                "active_model_id": "Qwen/Qwen3-8B",
                "brain_backend": "helm_8b_grade1_bf16_live_gpu",
                "decided_by": "helm_8b_grade1_bf16_solo",
                "gen_ms": 566.11,
                "chat_verified": True,
            }
        return {"ok": False}

    monkeypatch.setenv("HELM_OPT1_GPU_GATEWAY_URL", "https://mock-gw.invalid")
    monkeypatch.setenv("HELM_OPT1_GPU_GATEWAY_TOKEN", "simulated")
    monkeypatch.setenv("HELM_PUBLIC_MODE", "1")
    monkeypatch.delenv("HELM_PUBLIC_GPU_TALK_ENABLED", raising=False)
    monkeypatch.setattr(option1.Option1AlwaysOnOrchestrator, "_post_json", _mock_post)

    tok = AMC.issue_visitor_session_token()
    with TestClient(create_app()) as client:
        r_disabled = client.post(
            "/api/glass_box/live_scan_schematic",
            headers={"X-HELM-Visitor-Token": tok},
            json={"prompt": "What is 2 + 2? Answer with the number.", "selected_models": ["qwen3-8b-live"]},
        )
        assert r_disabled.status_code == 200
        b_dis = r_disabled.json()["results"][0]
        assert b_dis["observed_answer"] == ""
        assert b_dis["answer_status"] == "unavailable"
        assert not any(u.endswith("/talk") for u, _, _ in seen_calls)

        seen_calls.clear()
        monkeypatch.setenv("HELM_PUBLIC_GPU_TALK_ENABLED", "1")
        r_enabled = client.post(
            "/api/glass_box/live_scan_schematic",
            headers={"X-HELM-Visitor-Token": tok},
            json={"prompt": "What is 2 + 2? Answer with the number.", "selected_models": ["qwen3-8b-live"]},
        )
        assert r_enabled.status_code == 200
        b_en = r_enabled.json()["results"][0]
        assert b_en["observed_answer"] == "4"
        assert b_en["answer_status"] == "live_observed"
        talk_calls = [(u, p, kw) for u, p, kw in seen_calls if u.endswith("/talk")]
        assert len(talk_calls) == 1
        assert talk_calls[0][1]["mode"] == "lower_self_direct"
        assert talk_calls[0][1]["skip_tts"] is True
        assert talk_calls[0][1]["history"] == []
        assert talk_calls[0][2].get("public_gpu_authorized") is True

    # (f) Frontend Atlas JS exposes pre-use disclosure, observed answer box, honest unavailable box, 0 innerHTML
    atlas_js = (STATIC_DIR / "helm_stage17e_atlas_pdf.js").read_text(encoding="utf-8")
    assert ".innerHTML" not in atlas_js
    assert "s17CapabilityNotice" in atlas_js
    assert "s17ObservedAnswerBox" in atlas_js
    assert "Observed Live Model Answer" in atlas_js
    assert "Observed Live Model Answer: Unavailable (0 Fabricated Text)" in atlas_js
    assert "Run Live Answer + 3D Circuit Trace" in atlas_js
    assert "Inspect Recorded 3D Circuit Trace (No Live Answer)" in atlas_js


def test_fwsp_dual_codec_mds_heal_vs_o4_non_mds_design_and_copy_alignment():
    """#236: Proves gf256_mds heals 2 erased weight rows 100% bit-exact, gf257_wht O4 intentionally
    raises RuntimeError on MDS heal while achieving 0-byte-diff recall + 0.0 residual deletion,
    and all Concierge + Glass-Box UI copy aligns with zero contradiction."""
    import hashlib as _hl
    import pytest as _pt
    import helm_ask_me_concierge as AMC
    import helm_fwsp_neural_os as FNOS

    payload = b"HELM_FWSP_DUAL_CODEC_PROOF_" * 64
    expected_sha = _hl.sha256(payload).hexdigest()

    # (a) gf256_mds: packs + physically wipes 2 weight rows [0, 1] + heals 100% bit-exact + 0-byte-diff recall + 0.0 residual
    bank_mds = FNOS.FWSPNeuralAssetBank(block_keys=16, chunk_width=512, codec_mode="gf256_mds", parity_rows=2)
    bank_mds.compile_asset_fwsp_o4(
        asset_id="proof_mds",
        title="MDS Proof",
        kind="data",
        mime_type="application/octet-stream",
        raw_bytes=payload,
        provenance="FWSP_DUAL_CODEC_TEST",
        enforce_widget_valve=False,
    )
    # Explicitly corrupt/wipe weight rows 0 and 1 before algebraic MDS recovery
    col0 = bank_mds.columns[0]
    if hasattr(col0, "dtype"):
        col0[0, :] = 0
        col0[1, :] = 0
    else:
        col0[0] = [0] * len(col0[0])
        col0[1] = [0] * len(col0[1])
    heal_rcpt = bank_mds.heal_erased_weight_rows(col_idx=0, erased_rows=[0, 1])
    assert heal_rcpt["ok"] is True
    assert heal_rcpt["recovered_rows"] == [0, 1]
    assert heal_rcpt["parity_rows_available"] == 2
    recalled_mds, r_mds = bank_mds.recall_asset_fwsp("proof_mds", run_valve_audit=False, use_torch_cuda=False)
    assert recalled_mds == payload
    assert r_mds.bit_exact_match is True and r_mds.recalled_sha256 == expected_sha
    del_mds = bank_mds.delete_asset_fwsp_o4("proof_mds")
    assert del_mds["ok"] is True and del_mds["max_post_erasure_residual"] == 0.0

    # (b) gf257_wht (O4): intentionally raises RuntimeError on MDS heal (0 parity rows by design),
    #     while achieving 0-byte-diff recall + 0.0 post-erasure residual deletion
    bank_o4 = FNOS.FWSPNeuralAssetBank(block_keys=16, chunk_width=512, codec_mode="gf257_wht", parity_rows=0)
    assert bank_o4.H is None
    assert bank_o4.parity_rows == 0
    bank_o4.compile_asset_fwsp_o4(
        asset_id="proof_o4",
        title="O4 Proof",
        kind="data",
        mime_type="application/octet-stream",
        raw_bytes=payload,
        provenance="FWSP_DUAL_CODEC_TEST",
        enforce_widget_valve=False,
    )
    with _pt.raises(RuntimeError, match="gf256_mds"):
        bank_o4.heal_erased_weight_rows(col_idx=0, erased_rows=[0, 1])
    recalled_o4, r_o4 = bank_o4.recall_asset_fwsp("proof_o4", run_valve_audit=False, use_torch_cuda=False)
    assert recalled_o4 == payload
    assert r_o4.bit_exact_match is True and r_o4.recalled_sha256 == expected_sha
    del_o4 = bank_o4.delete_asset_fwsp_o4("proof_o4")
    assert del_o4["ok"] is True and del_o4["max_post_erasure_residual"] == 0.0

    # (c) Concierge & Glass-Box UI copy have zero O4-heals-erased-rows contradiction
    kb = AMC.HELM_SELF_KNOWLEDGE
    assert "gf256_mds (1.2463 ms) & gf257_wht O4 (2.5293 ms) pack apps/knowledge with 0-byte diff, heal 2 erased rows" not in kb
    assert "0 MDS parity rows by design" in kb
    assert "algebraically heals 2 completely erased weight rows" in kb

    gb_js = (STATIC_DIR / "helm_glass_box.js").read_text(encoding="utf-8")
    gb_html = (STATIC_DIR / "helm_glass_box.html").read_text(encoding="utf-8")
    assert "Pack, Heal (+2 Rows) & Cold Recall" in gb_js
    assert "Pack & Fast Cold Recall (O4 WHT · 0-Mult)" in gb_js
    assert "HEALED (2 MDS rows · 100% bit-exact)" in gb_js
    assert "0-mult fast butterfly · 0 MDS parity rows; use gf256_mds for 2-row heal" in gb_js
    assert "helm_glass_box.js?v=20261226f" in gb_html
    assert "helm_stage17e_atlas_pdf.js?v=20261226e" in gb_html
    assert "helm_stage17_demos.js?v=20261226e" in gb_html


def test_nondestructive_vault_synthetic_proof_disclosure_and_exact_video_labels(monkeypatch):
    """#246/#247/#251: Verifies nondestructive /api/fwsp_os/vault/inventory synthetic-proof annotation,
    upfront disclosure across Chat > Vault, Living Vault, and Glass-Box Vault popover, exact 832x480
    Pelican catalog labeling (0 false 720p), and Old Japan 720p (1280x704) + separate 4K (3840x2160)
    disk upscale distinction."""
    import copy
    import helm_always_on_option1 as option1
    import helm_fwsp_vault_explorer as FVE
    from helm_ui import explorer_shell as ES

    proof_ids = [
        "vault_s3_movies_videos_helm_cosmos_8k_gf256_proof_mp4_24d85cf4",
        "vault_s3_movies_videos_helm_nebula_8k_proof_mp4_1155c7f2",
        "vault_s3_movies_videos_helm_nebula_8k_lossless_proof_mp4_1155c7f2",
    ]
    stored_worker_records = [
        {
            "item_id": pid,
            "title": pid,
            "folder": "/Movies & Videos",
            "kind": "movie",
            "byte_size": 4200000,
            "resolution": "7680x4320 (8K)",
            "sha256": "deadbeef1234",
            "stream_url": f"/api/fwsp_os/vault/media/{pid}",
        }
        for pid in proof_ids
    ] + [
        {
            "item_id": "vault_s3_movies_videos_real_clip_9999",
            "title": "Real Clip",
            "folder": "/Movies & Videos",
            "kind": "movie",
            "byte_size": 512000,
            "sha256": "cafebabe5678",
            "stream_url": "/api/fwsp_os/vault/media/vault_s3_movies_videos_real_clip_9999",
        }
    ]
    before_snapshot = copy.deepcopy(stored_worker_records)

    def _fake_post(self, url, token, payload, **kwargs):
        if payload.get("action") == "vault_list_all":
            return {"ok": True, "items": stored_worker_records}
        return {"ok": False}

    monkeypatch.setenv("HELM_PUBLIC_MODE", "1")
    monkeypatch.setenv("HELM_UNFETTERED_ACCESS", "1")
    monkeypatch.setenv("HELM_OPT1_GPU_GATEWAY_URL", "https://mock-gw.invalid")
    monkeypatch.setenv("HELM_OPT1_GPU_GATEWAY_TOKEN", "simulated")
    monkeypatch.setattr(option1.Option1AlwaysOnOrchestrator, "_post_json", _fake_post)

    with TestClient(create_app()) as client:
        r_inv = client.get("/api/fwsp_os/vault/inventory?limit=200")
    assert r_inv.status_code == 200
    body = r_inv.json()
    assert body["ok"] is True
    by_id = {it["item_id"]: it for it in body["items"]}
    # (a) Nondestructive read-time annotation: stored records untouched, all 3 proof items annotated cleanly
    assert stored_worker_records == before_snapshot
    for pid in proof_ids:
        it = by_id[pid]
        assert it["synthetic_proof"] is True
        assert it["synthetic_badge"] == "SYNTHETIC PROOF DATA"
        assert "0 video frames" in it["synthetic_disclosure"]
        assert it["video_frames"] == 0
        assert it["byte_size"] == 4200000
        assert it["sha256"] == "deadbeef1234"
        assert "7680x4320" not in str(it.get("resolution") or "")
    real_it = by_id["vault_s3_movies_videos_real_clip_9999"]
    assert not real_it.get("synthetic_proof")

    # (b) Upfront disclosure across Chat > Vault, Living Vault (explorer_shell + helm_os.js), and Glass-Box Vault popover
    os_js = (STATIC_DIR / "helm_os.js").read_text(encoding="utf-8")
    assert "SYNTHETIC PROOF DATA · Repeated test data · 0 video frames (not playable video)" in os_js
    assert 'row.synthetic_proof ? "Preview (Notice)" : "Preview"' in os_js
    assert "it.synthetic_disclosure" in os_js

    assert "synthetic proof · 0 frames" in ES.TEMPLATE
    assert "SYNTHETIC PROOF DATA · 0 video frames (not playable video)" in ES.TEMPLATE
    assert "row.synthetic_disclosure" in ES.TEMPLATE
    assert ".innerHTML" not in ES.TEMPLATE

    gb_js = (STATIC_DIR / "helm_glass_box.js").read_text(encoding="utf-8")
    assert "Synthetic proof · 0 video frames" in gb_js
    assert 'badge: isSynthProof ? "Synthetic Proof" : "Vault"' in gb_js
    assert "Number(it.byte_size || it.size_bytes || 0)" in gb_js
    assert ".innerHTML" not in gb_js

    # (c) Run #153 Pelican catalog entry fixed to exact 832x480 (no false 720p) while preserving item_id & stream_url
    cat_by_id = {c["item_id"]: c for c in FVE._BUILTIN_FWSP_CATALOG}
    pel = cat_by_id["fwsp_builtin_mov_r153_pelican"]
    assert pel["stream_url"] == "/api/fwsp_os/stream/mov_r153_pelican_wan21"
    assert "832×480" in pel["title"]
    assert "832×480" in pel["content"]
    assert "720p" not in pel["title"].lower()
    assert "720p" not in pel["content"].lower()

    # (d) Old Japan keeps 720p WITH exact 1280x704 AND distinguishes separate 4K (3840x2160) disk upscale
    oj_mov = cat_by_id["fwsp_builtin_mov_r156_old_japan"]
    oj_pic = cat_by_id["fwsp_builtin_pic_r156_old_japan"]
    assert "720p" in oj_mov["title"] and "1280×704" in oj_mov["title"]
    assert "1280×704" in oj_mov["content"] and "3840×2160" in oj_mov["content"] and "fwsp_i2v_old_japan_sunset_4k.mp4" in oj_mov["content"]
    assert "720p" in oj_pic["title"] and "1280×704" in oj_pic["title"]
    srv_src = (STATIC_DIR.parent.parent / "helm_ui" / "server.py").read_text(encoding="utf-8")
    assert "720p (1280×704)" in srv_src
    assert "4K (3840×2160 Disk Upscale from 1280×704)" in srv_src
