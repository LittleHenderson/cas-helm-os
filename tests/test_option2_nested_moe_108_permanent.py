"""Option 2 (8+100 BF16 Nested MoE zero-pickle S3 hydration) & Option 1 universal JS verifier tests."""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import helm_higher_self_bridge as HSB
import helm_nested_moe_router as MOE


def test_option1_catches_for_let_scope_leak_unclosed_tag_and_external_lib():
    bad_for = (
        "const c = document.getElementById('c');\n"
        "function calc(x) {\n"
        "  for (let n = 0; n < 50; n++) { if (x > 2) break; }\n"
        "  return n;\n"
        "}\n"
        "c.addEventListener('click', () => calc(1));\n"
    )
    ok_for, err_for = HSB._check_js_syntax_pure_python(bad_for)
    assert not ok_for and "js_for_let_scope_leak" in err_for

    bad_ext = (
        "const c = document.getElementById('c');\n"
        "function draw() { const rgb = chroma.hsl(210, 100, 60).rgb(); return rgb; }\n"
        "c.addEventListener('click', draw);\n"
    )
    ok_ext, err_ext = HSB._check_js_syntax_pure_python(bad_ext)
    assert not ok_ext and "js_undefined_external_lib:chroma" in err_ext

    ok_tag, err_tag = HSB.verify_studio_js_code(
        "<main><canvas id='appCanvas' class='stage-canvas'\n</main>",
        "const c = document.getElementById('appCanvas'); c.addEventListener('click', () => { const z = 1 + 2; return z; });",
    )
    assert not ok_tag and "malformed_html_unclosed_tag" in err_tag


def test_nested_moe_zero_pickle_bank_hydration_roundtrip(tmp_path: Path):
    r1 = MOE.NestedMoEDeltaBrainRouter(hidden_dim=64, warm_capacity=8)
    # Store 8 Tier-1 Core + 2 Tier-2 Cold real BF16 buffers via ZipNN + GF(2^8) MDS
    sample_eids = [e for e in r1.expert_order if int(r1.experts[e].get("tier", 2)) == 1] + ["E001", "E100"]
    npz_arrays = {}
    experts_meta = {}
    for idx, eid in enumerate(sample_eids):
        # Smooth BF16-like buffer (32-bit float -> uint16 high-half BF16 pattern)
        arr_u16 = np.full(1024, 0x3C00 + (idx % 16), dtype=np.uint16)
        raw_bf16 = arr_u16.tobytes()
        res = r1.store_delta_brain(eid, raw_bf16, sparsity_pct=0.0004)
        assert res["ok"] is True
        ent = r1._cold_vault[eid]
        w_arr = np.ascontiguousarray(ent["W_gf256"], dtype=np.uint8)
        npz_arrays[f"W_{eid}"] = w_arr
        experts_meta[eid] = {
            "expert_id": eid,
            "tier": int(r1.experts[eid]["tier"]),
            "teacher": ent["teacher"],
            "seed_u64": int(ent["seed_u64"]),
            "chunk_width": int(ent["chunk_width"]),
            "payload_len": int(ent["payload_len"]),
            "raw_bf16_bytes": int(ent["raw_bf16_bytes"]),
            "raw_bf16_sha256": str(ent["raw_bf16_sha256"]),
            "zipnn_ratio": float(ent["zipnn_ratio"]),
            "encrypted": False,
            "stored_at_utc": str(ent["stored_at_utc"]),
        }

    vz_p = tmp_path / "nested_moe_108_vault.npz"
    np.savez(str(vz_p), **npz_arrays)
    vz_sha = hashlib.sha256(vz_p.read_bytes()).hexdigest()
    mf_p = tmp_path / "nested_moe_108_manifest.json"
    mf_p.write_text(json.dumps({
        "schema": "helm.nested_moe.bank_manifest/1",
        "permanent_on_reboot": True,
        "vault_npz_sha256": vz_sha,
        "experts": experts_meta,
    }), encoding="utf-8")

    # Cold hydrate into fresh router (simulating GPU reboot!)
    r2 = MOE.NestedMoEDeltaBrainRouter(hidden_dim=64, warm_capacity=8)
    h = r2.hydrate_bank_bundle(mf_p, vz_p)
    assert h["ok"] is True
    assert h["loaded_experts"] == len(sample_eids)
    assert h["warm_core_loaded"] == 8
    assert h["permanent_on_reboot"] is True

    tel = r2.telemetry()
    assert tel["moe_hot_experts_loaded"] == 8
    assert tel["installed_delta_brains"] == len(sample_eids)
    assert tel["bank_hydrated_from_s3"] is True
    assert tel["permanent_on_reboot"] is True

    # Cold Tier-2 specialist S100 must hot-swap bit-exact with 0% Law 7C interference
    act = r2.activate_k1_specialist("E100")
    assert act["ok"] is True and act["bit_exact"] is True and act["active_k"] == 1
    assert act["recalled_sha256"] == experts_meta["E100"]["raw_bf16_sha256"]


def test_nested_moe_offline_s3_hydration_safe(monkeypatch):
    monkeypatch.delenv("HELM_OPT1_S3_BUCKET", raising=False)
    r = MOE.NestedMoEDeltaBrainRouter(hidden_dim=64, warm_capacity=8)
    out = r.hydrate_from_s3_if_configured(force=True)
    assert out["ok"] is False and out["reason"] == "no_s3_bucket_configured"


def test_option3_launch_btn_contrast_and_honest_organs_moe_ui():
    html_src = (ROOT / "helm_ui" / "static" / "helm_os.html").read_text(encoding="utf-8")
    assert ".helm-launch-btn{" in html_src
    btn_line = next(ln for ln in html_src.splitlines() if ".helm-launch-btn{" in ln)
    assert "#f8fafc" in btn_line and "#020617;" not in btn_line
    assert '<script src="/static/helm_os.js?v=20261218a"></script>' in html_src
    js_src = (ROOT / "helm_ui" / "static" / "helm_os.js").read_text(encoding="utf-8")
    assert "moe.moe_hot_experts_loaded ?? 0" in js_src
    assert "moe.installed_delta_brains ?? 0" in js_src
