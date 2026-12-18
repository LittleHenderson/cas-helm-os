"""AWS Cloud pytest suite for HELM OS Phases 2, 3, and 4 (including mandatory Phase 3 Valve System tests)."""
from __future__ import annotations

import os
from fastapi.testclient import TestClient

import helm_apprentice_forge as AF
import helm_fwsp_lru_stream_cache as LC
import helm_fwsp_o4_accel as OA
import helm_cognitive_os_loop as LOOP
import helm_higher_self_bridge as HSB
import helm_cloud_vm_orchestrator as VMO


def test_phase3_valve_system_and_apprentice_forge():
    """MANDATORY Phase 3 Valve System (tks_meta_valve_controller) safety & Apprentice Forge checks."""
    res = AF.run_phase3_valve_and_apprentice_verification()
    assert res["ok"] is True, f"Phase 3 Valve suite failed: {res}"
    assert res["passed"] == res["total"]
    assert res["controller"] == "tks_meta_valve_controller"
    assert res["precision"] == "BF16_FULL_PRECISION_ZERO_CPU_QUANTIZATION"


def test_phase3_fwsp_o4_accelerator_bit_exact():
    """Phase 3 Smart Option 3: Walsh-Hadamard O4 accelerator must be 100.000000% SHA-256 bit-exact."""
    bench = OA.run_benchmark([16_384, 65_536])
    assert bench["ok"] is True
    assert bench["bit_exact_all"] is True
    assert len(bench["benchmarks"]) == 2
    for row in bench["benchmarks"]:
        assert row["bit_exact"] is True
        assert row["fast_recall_ms"] >= 0.0


def test_phase3_lru_stream_cache_eviction_and_bubble_release():
    """Phase 3 Smart Option 2: Byte-budgeted LRU eviction + clean Floating Bubble release."""
    cache = LC.FWSPLRUStreamCache(max_active_bytes=1_048_576, max_nvme_bytes=2_097_152)
    r1 = cache.stream_load("cart:a", title="A", byte_size=600_000)
    assert r1["ok"] is True
    r2 = cache.stream_load("cart:b", title="B", byte_size=600_000)
    assert r2["ok"] is True
    assert "cart:a" in (r2.get("evicted") or [])
    rel = cache.release("cart:b")
    assert rel["ok"] is True and rel["released"] is True and rel["freed_bytes"] == 600_000
    assert cache.status()["active_items_count"] == 0


def test_phase2_ui_morph_selector_repair_and_opaque_pills():
    """Verify nonexistent #osTopBar is repaired and opaque pill borders explicitly cover all 6 top pills."""
    fixed = LOOP._repair_and_expand_os_ui_css(
        "#osTopBar, #osOrgansPill { border: none !important; }",
        user_request="make label pill boarders opaque",
    )
    assert "#osTopBar" not in fixed
    assert "#osBrandPill" in fixed
    assert ".os-top-pill" in fixed
    assert "#osShelfPill" in fixed
    assert "#osBrowserPill" in fixed
    assert "rgba(56, 189, 248, 1)" in fixed


def test_phase2_to_4_public_api_endpoints(monkeypatch):
    """Verify all Phase 2-4 public cloud endpoints return HTTP 200 with zero leaks."""
    monkeypatch.setenv("HELM_PUBLIC_MODE", "1")
    import helm_public_cloud_app as PCA
    client = TestClient(PCA.app)

    r_sc = client.get("/api/fwsp_os/senior_council/status", headers={"X-Forwarded-For": "198.51.100.71"})
    assert r_sc.status_code == 200
    sc = r_sc.json()
    assert sc["full_lower_self_parity"] is False
    assert sc["parity_verified"] is False
    assert all(s["verified"] is False and "LIVE" not in s["status"] for s in sc["seats"])
    assert "qwen3_235b" in [s["id"] for s in sc["seats"]]
    assert "kimi_k3" in [s["id"] for s in sc["seats"]]

    r_ap = client.get("/api/fwsp_os/apprentice/status", headers={"X-Forwarded-For": "198.51.100.72"})
    assert r_ap.status_code == 200 and r_ap.json()["ok"] is True

    r_ca = client.get("/api/fwsp_os/cache/status", headers={"X-Forwarded-For": "198.51.100.73"})
    assert r_ca.status_code == 200 and r_ca.json()["ok"] is True

    r_ac = client.get("/api/fwsp_os/accel/status", headers={"X-Forwarded-For": "198.51.100.74"})
    assert r_ac.status_code == 200 and r_ac.json()["ok"] is True

    r_vm = client.get("/api/fwsp_os/cloud_vms/status", headers={"X-Forwarded-For": "198.51.100.75"})
    assert r_vm.status_code == 200
    vmd = r_vm.json()
    assert vmd["auto_shutdown_enforced"] is True
    assert vmd["apple_licensing_compliant"] is True
    assert vmd["idle_cost_usd_hr"] == 0.0

    r_vms = client.get("/api/fwsp_os/cloud_vms/stage?vm_id=aws_android_vm", headers={"X-Forwarded-For": "198.51.100.76"})
    assert r_vms.status_code == 200 and "HELM Phase 4" in r_vms.json()["html"]
