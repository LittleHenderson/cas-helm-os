"""Contract tests for HELM QSS & FWSP Before/After Neuron X-Ray + Amazon Ergo Open-Weights clearance."""
from __future__ import annotations

import hashlib
import shutil
import subprocess
from pathlib import Path

from fastapi.testclient import TestClient

REPO_ROOT = Path(__file__).resolve().parents[1]


def test_neuron_xray_js_and_os_js_zero_innerhtml_and_syntax():
    html_src = (REPO_ROOT / "helm_ui" / "static" / "helm_os.html").read_text(encoding="utf-8")
    assert "helm_neuron_xray.js?v=20261214b" in html_src
    assert '<script src="/static/helm_os.js?v=20261218b"></script>' in html_src
    assert 'id="osNeuronXraySection"' in html_src

    for name in ("helm_neuron_xray.js", "helm_os.js"):
        jsf = REPO_ROOT / "helm_ui" / "static" / name
        txt = jsf.read_text(encoding="utf-8")
        for forbidden in (".innerHTML", ".outerHTML", "insertAdjacentHTML", "document.write(", "eval("):
            assert forbidden not in txt, f"Forbidden DOM sink {forbidden} in {name}"
        if shutil.which("node"):
            rc = subprocess.run(["node", "--check", str(jsf)], capture_output=True, text=True)
            assert rc.returncode == 0, f"node --check failed for {name}: {rc.stderr}"

    xjs = (REPO_ROOT / "helm_ui" / "static" / "helm_neuron_xray.js").read_text(encoding="utf-8")
    assert "window.HelmNeuronXray" in xjs
    assert "mountSummaryPanel" in xjs
    assert "openModal" in xjs
    assert "renderIntoContainer" in xjs


def test_fwsp_before_after_receipt_from_real_bank():
    import helm_fwsp_neural_os as FNOS

    bank = FNOS.FWSPNeuralAssetBank(codec_mode="gf256_mds")
    p1 = b"<html><body><h1>Asset One</h1></body></html>" * 40
    p2 = b"<html><body><h1>Asset Two</h1></body></html>" * 40
    bank.compile_asset_fwsp_o4(
        asset_id="unit_asset_1",
        title="Unit Asset 1",
        kind="app",
        mime_type="text/html",
        raw_bytes=p1,
        enforce_widget_valve=False,
    )
    bank.compile_asset_fwsp_o4(
        asset_id="unit_asset_2",
        title="Unit Asset 2",
        kind="app",
        mime_type="text/html",
        raw_bytes=p2,
        enforce_widget_valve=False,
    )

    rcpt = bank.build_fwsp_before_after_xray_receipt(
        "unit_asset_2",
        teacher_model="unit-test",
    )
    assert rcpt["ok"] is True
    assert rcpt["has_before_after_receipt"] is True
    assert rcpt["kind"] == "fwsp_gf256_weight_matrix_cartridge"
    assert rcpt["changed_weights"] > 0
    assert rcpt["untouched_slots_proof"]["untouched_slots_exact_match"] is True
    assert rcpt["untouched_slots_proof"]["crosstalk_drift"] == 0.0
    assert rcpt["recall_proof"]["bit_exact"] is True
    assert rcpt["recall_proof"]["expected_sha256"] == hashlib.sha256(p2).hexdigest()
    assert rcpt["recall_proof"]["recalled_sha256"] == hashlib.sha256(p2).hexdigest()
    assert len(rcpt["sample_slot_diffs"]) > 0
    assert rcpt["microscope_grid"]["rows"] > 0 and rcpt["microscope_grid"]["cols"] > 0


def test_qss_before_after_receipt_helper_synthetic_bf16():
    import pytest
    try:
        import torch
    except Exception:
        pytest.skip("torch not installed in lightweight CPU container")

    import helm_quiet_slot_surgeon as QSS

    class _FakeMLP(torch.nn.Module):
        def __init__(self):
            super().__init__()
            self.down_proj = torch.nn.Linear(16, 12, bias=False, dtype=torch.bfloat16)

    class _FakeLayer(torch.nn.Module):
        def __init__(self):
            super().__init__()
            self.mlp = _FakeMLP()

    class _FakeInner(torch.nn.Module):
        def __init__(self):
            super().__init__()
            self.layers = torch.nn.ModuleList([_FakeLayer(), _FakeLayer()])

    class _FakeModel(torch.nn.Module):
        def __init__(self):
            super().__init__()
            self.model = _FakeInner()

    m = _FakeModel()
    selected = {0: [1, 4], 1: [2, 5]}
    deltas = {
        0: torch.full((12, 2), 0.125, dtype=torch.bfloat16),
        1: torch.full((12, 2), -0.25, dtype=torch.bfloat16),
    }
    orig_slices, modified = QSS.apply_and_snapshot(m, selected, deltas)
    assert modified > 0

    rcpt = QSS.build_qss_before_after_xray_receipt(
        m,
        selected,
        orig_slices,
        capsule_id="unit_qss_bf16_test",
        host_model_id="Qwen/Qwen3-8B",
        complement_sha256_before="a" * 64,
        complement_sha256_after="a" * 64,
    )
    assert rcpt["ok"] is True
    assert rcpt["has_before_after_receipt"] is True
    assert rcpt["precision"] == "BF16"
    assert rcpt["targeted_layers_count"] == 2
    assert rcpt["targeted_cols_count"] == 4
    assert rcpt["modified_elements"] == modified
    assert rcpt["global_delta_l2"] > 0.0
    assert rcpt["untouched_complement_proof"]["complement_exact_match"] is True
    assert rcpt["untouched_complement_proof"]["five_mind_locked"] is True
    assert len(rcpt["top_64_changed_neurons"]) > 0
    assert rcpt["top_64_changed_neurons"][0]["hex_bf16_before"].startswith("0x")
    assert rcpt["top_64_changed_neurons"][0]["hex_bf16_after"].startswith("0x")


def test_neuron_xray_api_endpoints_and_neural_fs_frontier_inclusion():
    from helm_ui.server import create_app

    app = create_app()
    client = TestClient(app)

    # 1. Summary endpoint lists real verified QSS (v2, v3) and all 5 Option 1 FWSP apps
    r_sum = client.get("/api/fwsp_os/neuron_xray/summary")
    assert r_sum.status_code == 200
    assert r_sum.headers.get("cache-control") == "no-store"
    sdata = r_sum.json()
    assert sdata["ok"] is True
    q_ids = {x["capsule_id"] for x in sdata["qss_surgeries"]}
    f_ids = {x["asset_id"] for x in sdata["fwsp_cartridges"]}
    assert "helm_g1_coding_and_computer_use_v2" in q_ids
    assert "helm_g1_coding_cu_and_design_v3" in q_ids
    for expected_fwsp in (
        "fwsp_opt1_beatforge_studio",
        "fwsp_opt1_fractal_odyssey",
        "fwsp_opt1_gravity_lab",
        "fwsp_opt1_creative_sketchpad",
        "fwsp_opt1_celestial_orrery",
    ):
        assert expected_fwsp in f_ids

    # 2. Real QSS v3 receipt endpoint returns real BF16 numbers + untouched complement SHA-256
    r_q = client.get("/api/fwsp_os/neuron_xray/qss/helm_g1_coding_cu_and_design_v3")
    assert r_q.status_code == 200
    qd = r_q.json()
    assert qd["has_before_after_receipt"] is True
    assert qd["modified_elements"] == 2325563
    assert qd["untouched_complement_proof"]["complement_exact_match"] is True
    assert len(qd["per_layer_stats"]) == 36
    assert len(qd["top_64_changed_neurons"]) == 64

    # 3. Legacy capsule without pre-snapshot MUST NEVER fabricate numbers!
    r_hist = client.get("/api/fwsp_os/neuron_xray/qss/self_mind_qs312_goldilocks")
    assert r_hist.status_code == 200
    hd = r_hist.json()
    assert hd["has_before_after_receipt"] is False
    assert hd["status"] == "HISTORICAL_NO_PRE_SNAPSHOT"

    # 4. Real FWSP Option 1 endpoint returns W_columns slot map + 0.000000 crosstalk + bit-exact recall
    r_f = client.get("/api/fwsp_os/neuron_xray/fwsp/fwsp_opt1_beatforge_studio")
    assert r_f.status_code == 200
    fd = r_f.json()
    assert fd["has_before_after_receipt"] is True
    assert fd["tensor_name"] == "W_columns"
    assert fd["untouched_slots_proof"]["untouched_slots_exact_match"] is True
    assert fd["recall_proof"]["bit_exact"] is True

    # 5. Neural Files tree & inspector include all 5 Option 1 apps + attached before/after X-Ray when .npz is present
    f_npz = REPO_ROOT / "docs" / "working" / "option1_frontier_fwsp_vault_20261213" / "helm_frontier_fwsp_v2.npz"
    r_tree = client.get("/api/fwsp_os/neural_fs/tree")
    assert r_tree.status_code == 200
    td = r_tree.json()
    if f_npz.is_file():
        fwsp_tree_ids = {x["asset_id"] for x in td.get("fwsp_files") or []}
        assert "fwsp_opt1_beatforge_studio" in fwsp_tree_ids
        assert "fwsp_opt1_gravity_lab" in fwsp_tree_ids
        r_insp = client.get("/api/fwsp_os/neural_file/inspect?asset_id=fwsp_opt1_beatforge_studio")
        assert r_insp.status_code == 200
        id_data = r_insp.json()
        assert id_data["ok"] is True
        assert id_data["live_recall_verification"]["bit_exact_match"] is True
        assert id_data["fwsp_before_after_xray"]["has_before_after_receipt"] is True


def test_amazon_ergo_open_weights_license_clearance():
    import helm_higher_self_bridge as HSB

    ergo = HSB.check_teacher_distillation_license("amazon_ergo")
    assert ergo["allowed"] is True
    assert ergo["license"] == "Amazon-Ergo-Open-Weights-License"
    kimi = HSB.check_teacher_distillation_license("kimi_k3")
    assert kimi["allowed"] is False
