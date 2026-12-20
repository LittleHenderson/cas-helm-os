"""Contract tests for Stage 14 (Unity Eye v4 + Defect 108-MoE + 5-Band Continuum)
and Stage 13 Batch 1 (OPU Early Loop Detector + Shadow Sham + Realized-State PCBA Atlas)."""
from __future__ import annotations

from pathlib import Path
from fastapi.testclient import TestClient
import numpy as np

import helm_fwsp_neural_os as FWSP
import helm_platonic_fractal_unity_eye_v4 as UE4
import helm_stage13_opu_dynamics as S13
import helm_vertical_continuum_router as VCR
from helm_ui.server import create_app

STATIC = Path(__file__).resolve().parents[1] / "helm_ui" / "static"


def test_stage14_unity_eye_v4_sparse_bounds_and_all_4_depths_reach_floor():
    b_desk = UE4.UnityEyeV4RecursiveMicroscope.max_guided_tiles_bound(1400, 880)
    b_phone = UE4.UnityEyeV4RecursiveMicroscope.max_guided_tiles_bound(390, 844)
    b_8k = UE4.UnityEyeV4RecursiveMicroscope.max_guided_tiles_bound(7680, 4320)
    assert b_desk["guided_sparse_max_tiles"] < 60 and b_desk["guided_sparse_max_tiles"] < b_desk["blind_4k_tiles"]
    assert b_phone["guided_sparse_max_tiles"] < 50
    assert b_8k["guided_sparse_max_tiles"] <= 53

    eye = UE4.UnityEyeV4RecursiveMicroscope()
    for sc, expected_d in (
        ("d1_layout_collapse", "d1"),
        ("d3_mobile_edge_clip", "d3"),
        ("d4_frozen_canvas", "d4"),
        ("l5_7_low_contrast", "d2"),
    ):
        b0, b1, _, _, _ = UE4.make_synthetic_defect_pair(sc, width=160, height=96)
        r = eye.inspect_address(b0, b1, depth=expected_d, auto_dive_to_floor=True)
        assert r["ok"] is True
        assert r["physical_floor_reached"] is True
        assert r["fractal_address"].startswith(expected_d.upper() + ".")
        assert r["active_lens"]["stage"] in (2, 3)


def test_stage14_part_b_defect_driven_108_moe_4_of_4_demos():
    for sc, exp_id in (
        ("d1_layout_collapse", "C3"),
        ("d3_mobile_edge_clip", "E068"),
        ("d4_frozen_canvas", "C4"),
        ("l5_7_low_contrast", "E069"),
    ):
        res = UE4.run_defect_auto_dispatch_demo(sc)
        assert res["ok"] is True
        assert res["moe_dispatch"]["k_active"] == 1
        assert res["moe_dispatch"]["law_7c_blending_pct"] == 0.0
        assert res["moe_dispatch"]["selected_expert_id"] == exp_id
        assert res["moe_dispatch"]["selected_neural_uri"] == f"neural://nested_moe/{exp_id}"
        assert res["pixel_heal_verified"] is True


def test_stage14_part_c_5_band_continuum_and_meta_valve_block():
    vcr = VCR.VerticalContinuumRouter()
    b1 = vcr.route(task_text="quick hello", domain="general", domain_complexity=0.10)
    b2 = vcr.route(task_text="css contrast", domain="ui", domain_complexity=0.45, unity_eye_v4_receipt={"primary_defect": {"severity": "MEDIUM"}})
    b3 = vcr.route(task_text="layout geometry", domain="ui", domain_complexity=0.50, unity_eye_v4_receipt={"primary_defect": {"severity": "MEDIUM"}}, fractal_lacunarity="5/7", strike_count=1)
    b4 = vcr.route(task_text="animation loop", domain="gaming", domain_complexity=0.65, unity_eye_v4_receipt={"primary_defect": {"severity": "HIGH"}}, strike_count=2, cjt_stress_elevated=False)
    b5 = vcr.route(task_text="cross family conflict", domain="security", domain_complexity=0.95, unity_eye_v4_receipt={"primary_defect": {"severity": "CRITICAL"}}, strike_count=3, cjt_stress_elevated=True, cross_family_disagreement=True, safety_or_audit_stakes=True)
    assert [b1["selected_band"], b2["selected_band"], b3["selected_band"], b4["selected_band"], b5["selected_band"]] == [1, 2, 3, 4, 5]
    assert b5["downward_absorption_plan"]["triggered"] is True
    assert b5["downward_absorption_plan"]["live_gpu_mutated"] is False
    blk = vcr.route(task_text="blocked", meta_valve_blocked=True)
    assert blk["ok"] is False and blk["selected_band"] == 0


def test_stage13_batch1_opu_dynamics_and_fwsp_do_not_break():
    payload = b"HELM Stage 13 Do-Not-Break FWSP 0-byte diff check"
    for codec in ("gf256_mds", "gf257_wht"):
        bank = FWSP.FWSPNeuralAssetBank(tier=f"t_{codec}", block_keys=16, chunk_width=256, seed=7, codec_mode=codec, pre_codec="zlib", parity_rows=2 if codec == "gf256_mds" else 0, pack_subchunks=True)
        bank.compile_asset_fwsp_o4(asset_id="k1", title="t", kind="bytes", mime_type="application/octet-stream", raw_bytes=payload, provenance="TEST", enforce_widget_valve=False)
        recalled, _ = bank.recall_asset_fwsp("k1")
        assert recalled == payload

    rng = np.random.default_rng(42)
    det_l = S13.EarlyLoopCollapseDetector(window_size=24, cos_threshold=0.86)
    cyc = rng.normal(0.0, 1.0, (4, 64)).astype(np.float32)
    r_l = [det_l.observe_step(cyc[i % 4] + rng.normal(0.0, 0.02, 64).astype(np.float32)) for i in range(28)][-1]
    det_c = S13.EarlyLoopCollapseDetector(window_size=24, cos_threshold=0.86)
    r_c = [det_c.observe_step(rng.normal(0.0, 1.0, 64).astype(np.float32)) for _ in range(28)][-1]
    assert r_l["collapse_risk"] > r_c["collapse_risk"]
    assert r_l["early_warning_triggered"] is True
    assert r_c["early_warning_triggered"] is False

    v_ref = rng.normal(0.0, 1.0, (16, 16)).astype(np.float32)
    v_sh = S13.make_matched_budget_shadow_sham([v_ref])[0]
    assert abs(float(np.linalg.norm(v_ref)) - float(np.linalg.norm(v_sh))) < 1e-4
    emb = S13.verify_chronological_embargo([1.0, 2.0], [10.0, 11.0], min_embargo_gap=5.0)
    assert emb["zero_future_leakage"] is True
    audit = S13.audit_claim_vs_base_and_shadow_sham(
        claim_name="test_claim",
        treatment_scores=[0.95] * 8,
        base_scores=[0.40] * 8,
        shadow_sham_scores=[0.45] * 8,
    )
    assert audit["beats_both_base_and_sham"] is True

    atlas = S13.RealizedStatePCBAAtlas()
    col = np.ones((24, 64), dtype=np.float64) * 5.0 + rng.normal(0.0, 1e-4, (24, 64))
    sat = S13.profile_realized_operating_cell(col, cell_id="sat", layer_idx=34)
    assert atlas.drs_prospective_preflight_guard(sat)["ok"] is False


def test_stage14_and_13_http_endpoints_and_static_security(monkeypatch):
    monkeypatch.setenv("HELM_PUBLIC_MODE", "1")
    js = (STATIC / "helm_glass_box.js").read_text(encoding="utf-8")
    html = (STATIC / "helm_glass_box.html").read_text(encoding="utf-8")
    assert ".innerHTML" not in js and ".innerHTML" not in html
    assert 'id="v4MicroscopeCard"' in html
    assert 'id="stage14ContinuumCard"' in html
    assert 'id="stage14MoeDemoCard"' in html
    assert 'id="stage13OpuCard"' in html

    client = TestClient(create_app())
    r_tel = client.get("/api/glass_box/telemetry")
    assert r_tel.status_code == 200
    assert "stage14_vertical_continuum" in r_tel.json()
    assert "stage14_unity_eye_v4" in r_tel.json()

    r_org = client.get("/api/studio/cognitive_organs")
    assert r_org.status_code == 200
    assert "stage14_vertical_continuum" in r_org.json()

    r_v4 = client.post("/api/glass_box/unity_eye_v4/dive", json={"depth": "d3", "auto_dive_to_floor": True})
    assert r_v4.status_code == 200 and r_v4.json()["physical_floor_reached"] is True

    r_def = client.post("/api/glass_box/stage14/defect_demo", json={"scenario": "d3_mobile_edge_clip"})
    assert r_def.status_code == 200 and r_def.json()["pixel_heal_verified"] is True

    r_con = client.post("/api/glass_box/stage14/continuum_route", json={"preset": "band5"})
    assert r_con.status_code == 200 and r_con.json()["selected_band"] == 5

    r_s13 = client.post("/api/glass_box/stage13/opu_probe", json={"mode": "full_batch1"})
    assert r_s13.status_code == 200 and r_s13.json()["do_not_break_fwsp_untouched"] is True


def test_stage13_batch2_reciprocal_mutual_suppression_gate() -> None:
    gate = S13.ReciprocalMutualSuppressionGate(gamma=0.58, steps=12)
    # 1. Contradictory UI plans resolved without oscillation
    ui_res = gate.arbitrate_unity_eye_repair_plans([
        {"id": "mobile_max_width_100pct", "evidence_score": 0.90, "mutates_properties": ["width"], "conflicts_with": ["fixed_420px"]},
        {"id": "fixed_420px", "evidence_score": 0.55, "mutates_properties": ["width"], "conflicts_with": ["mobile_max_width_100pct"]},
    ])
    assert ui_res["ok"] is True
    assert ui_res["selected_plan_id"] == "mobile_max_width_100pct"
    assert ui_res["oscillation_prevented"] is True
    assert ui_res["law_7c_blending_pct"] == 0.0

    # 2. Symmetric contradiction triggers fail-closed MUTUAL_VETO_CONFLICT
    veto_res = gate.arbitrate_unity_eye_repair_plans([
        {"id": "plan_a", "evidence_score": 0.80, "mutates_properties": ["display"], "conflicts_with": ["plan_b"]},
        {"id": "plan_b", "evidence_score": 0.795, "mutates_properties": ["display"], "conflicts_with": ["plan_a"]},
    ])
    assert veto_res["mutual_veto_triggered"] is True
    assert veto_res["verdict"] == "MUTUAL_VETO_CONFLICT"

    # 3. Night Tram code-invariant contradiction suppressed while preserving compatible branches
    code_res = gate.arbitrate_code_invariants([
        {"id": "valid_0_23", "support_score": 0.93, "contradicts": ["stale_cap_21"]},
        {"id": "stale_cap_21", "support_score": 0.45, "contradicts": ["valid_0_23"]},
        {"id": "overnight_elm", "support_score": 0.90, "contradicts": []},
    ])
    assert code_res["ok"] is True
    assert "valid_0_23" in code_res["resolved_clause_ids"]
    assert "overnight_elm" in code_res["resolved_clause_ids"]
    assert "stale_cap_21" in code_res["suppressed_clause_ids"]

    # 4. Already-passing consistent code preserved 100% untouched (0 regressions)
    clean_res = gate.arbitrate_code_invariants([
        {"id": "c1", "support_score": 0.85, "contradicts": []},
        {"id": "c2", "support_score": 0.80, "contradicts": []},
    ])
    assert clean_res["verdict"] == "CONSISTENT_ALL_PRESERVED"
    assert clean_res["preserved_untouched"] is True
    assert clean_res["resolved_clause_ids"] == ["c1", "c2"]
