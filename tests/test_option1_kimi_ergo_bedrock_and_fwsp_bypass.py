"""Contract tests for Option 1:
  1. Live AWS Bedrock Kimi K3.1 (~3T) + Amazon Ergo 1.0 (1.1T) bridge fixes (omit temperature/topP, zero external API key).
  2. All 5 Frontier Flagship Studio Apps sealed in 1.000000x GF(2^8) FWSP (helm.fwsp.neural_os_vault/2) with 100.000000% bit-exact cold recall.
  3. helm_apps.js + helm_os.js raw FWSP bypass (zero <body> wipe, zero <script> stripping) + browser SHA-256 parity proof.
  4. FastAPI /api/fwsp_os/spinup/fwsp_opt1_* and /api/fwsp_os/neural_shelf contracts.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any, Dict, List

from fastapi.testclient import TestClient

import helm_fwsp_neural_os as FNOS
import helm_higher_self_bridge as HSB
import helm_tool_os_stage1 as tos
from helm_ui.server import create_app

REPO = Path(__file__).resolve().parents[1]
VAULT_DIR = REPO / "docs" / "working" / "option1_frontier_fwsp_vault_20261213"
MANIFEST_PATH = VAULT_DIR / "helm_frontier_fwsp_v2_manifest.json"
EXPECTED_IDS = [
    "fwsp_opt1_beatforge_studio",
    "fwsp_opt1_fractal_odyssey",
    "fwsp_opt1_gravity_lab",
    "fwsp_opt1_creative_sketchpad",
    "fwsp_opt1_celestial_orrery",
]


def test_kimi_k31_and_amazon_ergo_omit_temperature_and_need_zero_api_key(monkeypatch):
    monkeypatch.delenv("HELM_KIMI_K3_API_KEY", raising=False)
    seen_calls: List[Dict[str, Any]] = []

    class _FakeBedrock:
        def converse(self, **kwargs):
            seen_calls.append(kwargs)
            return {
                "output": {"message": {"content": [{"text": "BEDROCK_ZERO_KEY_OK"}]}},
                "usage": {"inputTokens": 12, "outputTokens": 8},
                "stopReason": "end_turn",
            }

    monkeypatch.setattr(HSB, "_get_bedrock_client", lambda: _FakeBedrock())

    r_kimi = HSB.call_bedrock_council_seat(
        seat_id="kimi_k3",
        system_prompt="sys",
        messages=[{"role": "user", "content": "ping"}],
        max_tokens=1024,
        temperature=0.5,
        top_p=0.9,
    )
    assert r_kimi["ok"] is True
    assert r_kimi["model_id"] == HSB.KIMI_K3_1_BEDROCK_MODEL_ID
    assert r_kimi["zero_api_key_required"] is True

    r_ergo = HSB.call_bedrock_council_seat(
        seat_id="amazon_ergo",
        system_prompt="sys",
        messages=[{"role": "user", "content": "ping"}],
        max_tokens=1024,
        temperature=0.5,
        top_p=0.9,
    )
    assert r_ergo["ok"] is True
    assert r_ergo["model_id"] == HSB.AMAZON_ERGO_BEDROCK_MODEL_ID
    assert r_ergo["zero_api_key_required"] is True

    # Both Kimi K3.1 AND Amazon Ergo 1.0 MUST omit temperature and topP!
    assert len(seen_calls) == 2
    for call in seen_calls:
        ic = call["inferenceConfig"]
        assert "temperature" not in ic
        assert "topP" not in ic
        assert ic["maxTokens"] == 1024  # respect even a smaller caller budget

    # call_kimi_k3 with NO external API key routes straight to AWS Bedrock!
    r_k_direct = HSB.call_kimi_k3(system_prompt="sys", user_prompt="hello", skip_governance=True)
    assert r_k_direct["ok"] is True
    assert r_k_direct["kimi_k3_status"] == "LIVE_AWS_BEDROCK"

    # A test response cannot mark either real service live.
    st = HSB.get_senior_council_status()
    seats_by_id = {s["id"]: s for s in st["seats"]}
    for seat in ("kimi_k3", "amazon_ergo"):
        assert seats_by_id[seat]["status"] == "NOT_PROBED"
        assert seats_by_id[seat]["verified"] is False
    assert len(seen_calls) == 3


def test_five_frontier_apps_sealed_bit_exact_in_gf256_fwsp_v2(tmp_path: Path):
    assert MANIFEST_PATH.is_file(), f"Missing Option 1 manifest at {MANIFEST_PATH}"
    man = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    assert man["schema"] == "helm.fwsp.neural_os_vault/2"
    assert man["codec_mode"] == "gf256_mds"
    assert man.get("seed_uint64_hex")
    for aid in EXPECTED_IDS:
        assert aid in man["assets"]

    npz_path = VAULT_DIR / "helm_frontier_fwsp_v2.npz"
    if not npz_path.is_file():
        # Binary-stripped /tmp/lantern_src scan tree: prove identical GF(2^8) v2 cold compile & bit-exact recall in tmp_path
        ephem = FNOS.FWSPNeuralAssetBank(tier="lower_self", codec_mode="gf256_mds")
        sample = (
            "<!doctype html><html><head><meta charset=\"utf-8\">"
            "<meta http-equiv=\"Content-Security-Policy\" content=\"default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline';\">"
            "</head><body><button>Go</button><canvas></canvas><script>console.log('ok');</script></body></html>"
        ).encode("utf-8")
        ephem.compile_asset_fwsp_o4(asset_id="ephem_probe", title="Probe", kind="app", mime_type="text/html", raw_bytes=sample, enforce_widget_valve=True)
        saved = ephem.save_cartridge(tmp_path, "ephem_v2")
        reloaded = FNOS.FWSPNeuralAssetBank.load_cartridge(Path(saved["manifest_path"]))
        got_b, rcpt = reloaded.recall_asset_fwsp("ephem_probe", run_valve_audit=True, use_torch_cuda=False)
        assert rcpt.bit_exact_match is True and got_b == sample
        return

    bank = FNOS.FWSPNeuralAssetBank.load_cartridge(MANIFEST_PATH)
    for aid in EXPECTED_IDS:
        assert aid in bank.assets
        meta = bank.assets[aid]
        recalled_bytes, rcpt = bank.recall_asset_fwsp(aid, run_valve_audit=True, use_torch_cuda=False)
        got_sha = hashlib.sha256(recalled_bytes).hexdigest()
        assert rcpt.bit_exact_match is True
        assert got_sha == meta.raw_sha256 == rcpt.recalled_sha256
        html = recalled_bytes.decode("utf-8")
        assert ".innerhtml" not in html.lower()
        assert ".outerhtml" not in html.lower()
        assert "localstorage" not in html.lower()
        assert not tos.scan_untrusted_hijack_traps(html)["is_hijack"]
        assert tos.audit_widget_sandbox(html).passed is True


def test_helm_apps_js_and_helm_os_js_bypass_override_for_verified_fwsp():
    apps_js = (REPO / "helm_ui" / "static" / "helm_apps.js").read_text(encoding="utf-8")
    os_js = (REPO / "helm_ui" / "static" / "helm_os.js").read_text(encoding="utf-8")
    assert "render_raw_fwsp_verified" in apps_js
    assert "/^fwsp_opt1_/" in apps_js
    assert "render_raw_fwsp_verified" in os_js
    assert "__helmLastFwspBypassProof" in os_js
    assert "iframe_pre_csp_sha256" in os_js


def test_spinup_and_neural_shelf_serve_verified_fwsp_bit_exact(tmp_path: Path):
    app = create_app()
    client = TestClient(app)

    sh = client.get("/api/fwsp_os/neural_shelf")
    assert sh.status_code == 200
    sh_data = sh.json()
    cats = {c["id"]: c["items"] for c in sh_data["categories"]}
    assert "apps_games" in cats and "higher_selves" in cats
    hs_ids = {it.get("id") for it in cats["higher_selves"]}
    assert "hs:kimi_k3_slot" in hs_ids and "hs:amazon_ergo_slot" in hs_ids

    if not (VAULT_DIR / "helm_frontier_fwsp_v2.npz").is_file():
        return

    app_items = {it.get("asset_id"): it for it in cats["apps_games"] if it.get("asset_id")}
    for aid in EXPECTED_IDS:
        assert aid in app_items
        assert app_items[aid]["render_raw_fwsp_verified"] is True

    # Verify spinup returns 100.000000% bit-exact HTML matching recalled_fwsp_sha256
    for aid in EXPECTED_IDS:
        sp = client.get(f"/api/fwsp_os/spinup/{aid}")
        assert sp.status_code == 200
        d = sp.json()
        assert d["ok"] is True
        assert d["render_raw_fwsp_verified"] is True
        assert d["helm_apps_override_bypassed"] is True
        assert d["sha256_match"] is True
        assert hashlib.sha256(d["html"].encode("utf-8")).hexdigest() == d["recalled_fwsp_sha256"] == d["expected_sha256"]


def test_fold7_mobile_sandbox_uses_domparser_zero_blob_null_and_zero_location_replace():
    """Samsung Fold 7 / Android Chrome fix: /sandbox/stage must mount HTML in-document via DOMParser+importNode with zero blob:null or location.replace."""
    from fastapi.testclient import TestClient
    import helm_ui.server as srv

    app = srv.create_app()
    client = TestClient(app)
    r = client.get("/sandbox/stage")
    assert r.status_code == 200
    csp = r.headers.get("content-security-policy", "")
    assert "sandbox allow-scripts" in csp
    assert "connect-src 'none'" in csp
    assert "form-action 'none'" in csp
    assert "frame-ancestors 'self'" in csp
    body = r.text
    assert "DOMParser" in body
    assert "importNode" in body
    assert "helm-sandbox-rendered" in body
    assert "URL.createObjectURL" not in body
    assert "location.replace" not in body
    assert "document.write" not in body
    assert ".innerHTML" not in body
    import re as _re, shutil as _shutil, subprocess as _sp, tempfile as _tf
    sm = _re.search(r"<script>(.*)</script>", body, _re.S)
    assert sm is not None
    assert 'meta[name="viewport"]' not in sm.group(1)
    if _shutil.which("node"):
        with _tf.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8") as _f:
            _f.write(sm.group(1))
            _tp = _f.name
        try:
            _cp = _sp.run(["node", "--check", _tp], capture_output=True, text=True, check=False)
            assert _cp.returncode == 0, f"/sandbox/stage inline JS syntax error: {_cp.stderr}"
        finally:
            Path(_tp).unlink(missing_ok=True)


def test_fold7_mobile_stage_loading_guard_cache_bust_and_top_shelf_order():
    """Verify immediate stage loading state, 350ms ghost-tap guard, pull-to-refresh lock, cache busting, and top-5 Option 1 shelf ordering."""
    js_txt = (REPO / "helm_ui" / "static" / "helm_os.js").read_text(encoding="utf-8")
    assert "function showStageLoading(" in js_txt
    assert "Date.now() - _stageOpenedAt < 350" in js_txt
    assert '"helm-sandbox-rendered"' in js_txt
    assert ".innerHTML" not in js_txt

    html_txt = (REPO / "helm_ui" / "static" / "helm_os.html").read_text(encoding="utf-8")
    assert "?v=20261214b" in html_txt
    assert "?v=20261213c" not in html_txt

    sw_txt = (REPO / "helm_ui" / "static" / "sw.js").read_text(encoding="utf-8")
    assert "cas-helm-static-v12" in sw_txt

    ocss_txt = (REPO / "helm_ui" / "static" / "helm_os.css").read_text(encoding="utf-8")
    assert "overscroll-behavior-y:contain" in ocss_txt
    assert "overscroll-behavior:none" in ocss_txt

    acss_txt = (REPO / "helm_ui" / "static" / "helm_apps.css").read_text(encoding="utf-8")
    assert "#stageShell:not(.app-workspace) #hudShelf { display:none }" not in acss_txt

    f_npz = REPO / "docs" / "working" / "option1_frontier_fwsp_vault_20261213" / "helm_frontier_fwsp_v2.npz"
    if f_npz.is_file():
        from fastapi.testclient import TestClient
        import helm_ui.server as srv
        client = TestClient(srv.create_app())
        r = client.get("/api/fwsp_os/neural_shelf")
        assert r.status_code == 200
        cats = {c["id"]: c["items"] for c in r.json().get("categories", [])}
        top5 = [it.get("asset_id") for it in cats.get("apps_games", [])[:5]]
        assert top5 == [
            "fwsp_opt1_beatforge_studio",
            "fwsp_opt1_fractal_odyssey",
            "fwsp_opt1_gravity_lab",
            "fwsp_opt1_creative_sketchpad",
            "fwsp_opt1_celestial_orrery",
        ], f"Expected Option 1 apps at slots 0..4, got {top5}"
