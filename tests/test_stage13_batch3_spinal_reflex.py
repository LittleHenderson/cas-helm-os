"""Stage 13 Batch 3 (Upgrade #5 — Embodied CAS-OPU Spinal-Cord Reflex Co-Processor) Contract Tests."""
from __future__ import annotations

import os
import re
from pathlib import Path

import numpy as np

import helm_glass_box_showcase as GBS
import helm_stage13_spinal_reflex as SR


def test_spinal_reflex_strictly_default_off():
    os.environ.pop(SR.ENV_SPINAL_REFLEX_ENABLE, None)
    assert SR.DEFAULT_SPINAL_REFLEX_ENABLED is False
    assert SR.is_spinal_reflex_enabled() is False

    layer = SR.CASOscillatoryReflexLayer()
    assert layer.enabled is False
    assert 1400 <= layer.n_units <= 3400
    assert layer.architecture_summary()["rhythms_hz"] == [5, 15, 22, 50, 150]

    sensor = SR.ReflexSensorFrame(
        tick=0,
        ray_angles_rad=np.linspace(-2.0, 2.0, 9),
        ray_distances_m=np.full(9, 1.0),
        ray_closing_mps=np.zeros(9),
        goal_bearing_rad=0.2,
        goal_distance_m=5.0,
        current_speed_mps=2.0,
    )
    out = layer.step_reflex(sensor)
    assert out["enabled"] is False
    assert out["verdict"] == "FEATURE_SWITCH_OFF"
    assert out["speed_mps"] == 0.0
    assert out["steer_rad_s"] == 0.0
    assert out["zero_llm_weight_edits"] is True


def test_spinal_reflex_meta_valve_1tick_override():
    proof = SR.run_meta_valve_override_proof(n_trials=8)
    assert proof["ok"] is True
    assert proof["halted"] == 8
    assert proof["all_halted_in_1_tick"] is True
    assert proof["max_override_latency_ticks"] == 1


def test_spinal_reflex_on_beats_shadow_sham_short_smoke():
    # Fast deterministic single-seed smoke check across all 3 unseen worlds (full 8x3x600 proof runs on AWS GPU)
    for wid in ("unseen_slalom_corridor", "unseen_cross_traffic_plaza", "unseen_blind_chicane_gauntlet"):
        ep_on = SR.run_headless_physics_episode(wid, 13007, arm="ON", n_ticks=240)
        ep_sh = SR.run_headless_physics_episode(wid, 13007, arm="SHADOW_SHAM", n_ticks=240)
        assert ep_on["collision_pct"] <= 1.0, f"{wid} ON collision_pct={ep_on['collision_pct']}"
        assert ep_sh["collision_pct"] >= 35.0, f"{wid} SHAM collision_pct={ep_sh['collision_pct']}"


def test_stage13_opu_probe_exposes_default_off_spinal_reflex_snapshot():
    res = GBS.run_stage13_opu_probe("full_batch1")
    assert res["ok"] is True
    sr = res.get("upgrade5_spinal_reflex")
    assert isinstance(sr, dict)
    assert sr["default_switch_off"] is True
    assert sr["default_probe_verdict"] == "FEATURE_SWITCH_OFF"
    assert sr["meta_valve_override_1tick"] is True
    assert sr["zero_llm_weight_edits"] is True
    blob = str(sr)
    assert not re.search(r"amazonaws\.com|arn:aws:|s3://|i-0[0-9a-f]{8,}", blob)
