"""test_block5_os_contracts_and_provenance.py -- Cloud verification suite for Block 5:
  - Upgrade 1: Native Evidence -> Claim -> Fact provenance, temporal validity, immutability, supersession
  - Upgrade 2 + Wave R5: /api/os/live_graph + /api/os/pcba_schematic + CCDL netlists (0 weight edits)
  - Upgrade 3: AWS Cost & 0/0/0 Cleanup Ledger + TKSMetaValveController Inline Owner Approval Cards
  - Upgrade 4: Live Connections Status Board + contracts/os & contracts/brain valid/invalid fixture pairs
  - Upgrade 5 + Security: Zero .innerHTML in helm_os_command_center.js + FastAPI route contract checks
"""
from __future__ import annotations

from pathlib import Path
import pytest

import helm_memory_compact as HMC
import helm_os_command_center as HCC
import helm_os_contracts as HOC

REPO_ROOT = Path(__file__).resolve().parent.parent


def test_upgrade1_evidence_claim_fact_immutability_and_supersession() -> None:
    store = HMC.RoleLinkedScoredCapStore(max_bytes=1400)
    # 1. Backward compatibility with existing capped store digest
    store.add("gpu", "fact", "system", "2026-12-16T00:00:00Z", "BF16 active", importance=0.9)
    digest_before = store.retrieval_off_digest()
    assert len(digest_before) == 64

    # 2. Cannot create VERIFIED_FACT with empty evidence (0 epistemic bluffs!)
    with pytest.raises(HMC.CompactRefused) as exc_bluff:
        store.provenance.record(
            target="claim_x",
            kind="fact",
            role="system",
            text="Unsupported rumor",
            source_evidence_ref="",
            epistemic_state="VERIFIED_FACT",
        )
    assert exc_bluff.value.code == "MISSING_SOURCE_EVIDENCE_REF"

    # 3. Record RAW_SIGNAL -> cannot jump straight to VERIFIED_FACT without CLAIM_PENDING_REVIEW
    raw = store.provenance.record(
        target="step3_policy",
        kind="fact",
        role="system",
        text="Old policy pasted full HTML.",
        source_evidence_ref="s3://bucket/receipt_v65.json",
        epistemic_state="RAW_SIGNAL",
        valid_from_utc="2026-12-16T10:00:00Z",
    )
    assert raw["colour_scale_mark"] == "⬜ GREY"
    # verified_only hides RAW_SIGNAL
    assert store.provenance.query(target="step3_policy", verified_only=True) == []

    # Immutable source_evidence_ref cannot be overwritten
    with pytest.raises(HMC.CompactRefused) as exc_imm:
        store.provenance.update_source_evidence_ref(raw["record_id"], "s3://bucket/tampered.json")
    assert exc_imm.value.code == "IMMUTABLE_SOURCE_EVIDENCE_REF"

    with pytest.raises(HMC.CompactRefused) as exc_skip:
        store.provenance.promote(raw["record_id"], "VERIFIED_FACT", reviewer="owner:wakil")
    assert exc_skip.value.code == "DISALLOWED_PROMOTION"

    # Proper staged promotion: RAW_SIGNAL -> CLAIM_PENDING_REVIEW -> VERIFIED_FACT
    c1 = store.provenance.promote(raw["record_id"], "CLAIM_PENDING_REVIEW", reviewer="system:audit")
    assert c1["epistemic_state"] == "CLAIM_PENDING_REVIEW"
    assert store.provenance.query(target="step3_policy", verified_only=True) == []

    f1 = store.provenance.promote(raw["record_id"], "VERIFIED_FACT", reviewer="owner:wakil")
    assert f1["epistemic_state"] == "VERIFIED_FACT"
    assert f1["colour_scale_mark"] == "✅ VALIDATED"
    assert len(store.provenance.query(target="step3_policy", verified_only=True, as_of_utc="2026-12-16T12:00:00Z")) == 1

    # 4. Supersession preserves history while excluding obsolete fact from default active query
    old_after, new_fact = store.provenance.supersede(
        f1["record_id"],
        new_text="Mode-1-First clean fresh rebuild achieves 0/11 echoes.",
        new_source_evidence_ref="s3://bucket/stage2_mode1_first.json",
        reviewer="owner:wakil",
        valid_from_utc="2026-12-17T01:00:00Z",
    )
    assert old_after["epistemic_state"] == "SUPERSEDED"
    assert old_after["superseded_by_id"] == new_fact["record_id"]
    assert old_after["valid_until_utc"] == "2026-12-17T01:00:00Z"

    active_now = store.provenance.query(target="step3_policy", as_of_utc="2026-12-17T02:00:00Z", verified_only=True)
    assert len(active_now) == 1
    assert active_now[0]["record_id"] == new_fact["record_id"]

    full_hist = store.provenance.query(target="step3_policy", include_history=True)
    assert len(full_hist) == 2
    assert full_hist[0]["superseded_by_id"] == full_hist[1]["record_id"]

    # Export/import state round-trip
    restored = HMC.ProvenanceMemoryLedger.import_state(store.provenance.export_state())
    assert len(restored.query(target="step3_policy", include_history=True)) == 2


def test_upgrade4_all_contract_valid_and_invalid_fixtures() -> None:
    audit = HOC.audit_all_contract_fixtures()
    assert audit["ok"] is True
    assert audit["contracts_total"] == 5
    assert audit["contracts_passed"] == 5
    for row in audit["results"]:
        assert row["valid_fixture_passed"] is True
        assert row["invalid_fixture_rejected"] is True


def test_live_command_center_payloads_pass_machine_checked_contracts() -> None:
    lg = HCC.get_live_graph_payload()
    ok_lg, err_lg = HOC.validate_contract("os", "live_graph", lg)
    assert ok_lg, f"live_graph contract failed: {err_lg}"
    assert lg["brain_status"]["precision"] == "BF16"
    assert lg["brain_status"]["cpu_quantization"] is False
    assert lg["brain_status"]["qss_verified_count"] >= 11
    assert lg["brain_status"]["fwsp_verified_count"] >= 5
    assert lg["views"]["command_home"]["zero_residue_0_0_0"] is True

    pcba = HCC.get_pcba_schematic_payload("T4_ANTIBLUFF_UNCERTAINTY")
    ok_p, err_p = HOC.validate_contract("brain", "pcba_schematic", pcba)
    assert ok_p, f"pcba_schematic contract failed: {err_p}"
    assert pcba["readonly_audit"] is True
    assert pcba["permanent_weight_edits"] == 0
    assert len(pcba["active_topic"]["cmb_40cell_capacitor_bank"]) == 40
    assert pcba["active_topic"]["csb_safety_fuses"]["CSB_B3_ANTIBLUFF_FUSE"]["tripped"] is True

    ccdl_ok = HCC.get_pcba_ccdl_text("T1_APP_STUDIO_CLEAN")
    assert ccdl_ok["ok"] is True
    assert "BOARD T1_APP_STUDIO_CLEAN" in ccdl_ok["ccdl_text"]
    ccdl_bad = HCC.get_pcba_ccdl_text("../../etc/passwd")
    assert ccdl_bad["ok"] is False
    assert ccdl_bad["error"] == "INVALID_TOPIC_ID"

    cost = HCC.get_cost_ledger_and_approvals()
    ok_c, err_c = HOC.validate_contract("os", "cost_ledger_and_approvals", cost)
    assert ok_c, f"cost_ledger contract failed: {err_c}"
    assert cost["zero_residue_status"]["monthly_idle_usd"] == 0.0

    conn = HCC.get_connections_status()
    ok_cn, err_cn = HOC.validate_contract("os", "connections_status", conn)
    assert ok_cn, f"connections_status contract failed: {err_cn}"
    assert conn["contracts_verified"] is True

    mem = HCC.get_memory_provenance_payload()
    ok_m, err_m = HOC.validate_contract("brain", "memory_provenance", mem)
    assert ok_m, f"memory_provenance contract failed: {err_m}"
    assert mem["zero_prompt_bloat"] is True


def test_upgrade3_meta_valve_owner_approval_gating() -> None:
    # Unauthenticated blocked
    res_unauth = HCC.decide_owner_approval("ap_wave_r5b_emergency_scalpel", "APPROVE", owner_verified=False)
    assert res_unauth["ok"] is False
    assert res_unauth["error"] == "OWNER_AUTH_REQUIRED"

    # Missing prerequisites blocked by TKSMetaValveController even when owner-verified!
    res_interlock = HCC.decide_owner_approval("ap_promote_lacunarity_claim", "APPROVE", owner_verified=True)
    assert res_interlock["ok"] is False
    assert res_interlock["error"] == "META_VALVE_INTERLOCK_BLOCKED"
    assert res_interlock["valve_allowed"] is False

    # Valid prerequisites approved cleanly through TKSMetaValveController, then held cleanly
    res_ok = HCC.decide_owner_approval("ap_wave_r5b_emergency_scalpel", "APPROVE", owner_verified=True)
    assert res_ok["ok"] is True
    assert res_ok["decision"] == "APPROVED"
    assert res_ok["card"]["valve_telemetry"]["allowed"] is True

    res_hold = HCC.decide_owner_approval("ap_wave_r5b_emergency_scalpel", "HOLD", owner_verified=True)
    assert res_hold["ok"] is True
    assert res_hold["decision"] == "HELD"


def test_upgrade5_frontend_zero_innerhtml_and_html_wiring() -> None:
    js_path = REPO_ROOT / "helm_ui" / "static" / "helm_os_command_center.js"
    css_path = REPO_ROOT / "helm_ui" / "static" / "helm_os_command_center.css"
    html_path = REPO_ROOT / "helm_ui" / "static" / "helm_os.html"
    assert js_path.is_file() and css_path.is_file() and html_path.is_file()

    js_txt = js_path.read_text(encoding="utf-8")
    for forbidden in (".innerHTML", "insertAdjacentHTML", "document.write("):
        assert forbidden not in js_txt, f"Forbidden unsafe DOM sink {forbidden} found in helm_os_command_center.js!"

    html_txt = html_path.read_text(encoding="utf-8")
    for required_token in ("helm_os_command_center.css", "helm_os_command_center.js", "osCmdCenterPill", "osPcbaBoardPill", "osCostLedgerPill", "osConnectionsPill"):
        assert required_token in html_txt, f"Missing {required_token} wiring in helm_os.html!"


def test_block5_fastapi_routes_live_contract_smoke(monkeypatch) -> None:
    from fastapi.testclient import TestClient
    import helm_ui.server as HS

    monkeypatch.setenv("HELM_OWNER_APPROVAL_TOKEN", "block5-test-owner-token")
    app = HS.create_app()
    client = TestClient(app)

    # Unauthenticated /api/os/approvals must be rejected fail-closed!
    assert client.get("/api/os/approvals").status_code in (401, 403)

    owner_hdr = {"X-HELM-Owner-Token": "block5-test-owner-token"}
    for url in (
        "/api/os/live_graph",
        "/api/os/pcba_schematic",
        "/api/os/pcba_schematic?topic_id=T2_APP_STUDIO_CSS_LOOP",
        "/api/os/pcba_schematic/ccdl/T1_APP_STUDIO_CLEAN",
        "/api/os/cost_ledger",
        "/api/os/connections",
        "/api/os/memory_provenance",
        "/api/os/approvals",
    ):
        r = client.get(url, headers=owner_hdr if url == "/api/os/approvals" else None)
        assert r.status_code == 200, f"GET {url} returned {r.status_code}: {r.text[:200]}"
        assert r.headers.get("cache-control") == "no-store"
        body = r.json()
        assert body.get("ok") is True

    r_bad = client.get("/api/os/pcba_schematic/ccdl/INVALID_TOPIC")
    assert r_bad.status_code == 400
