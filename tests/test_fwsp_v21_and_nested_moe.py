"""Stage B (FWSP v2.1 Gates V1-V6, V9) & Stage C (Nested Neural OS 8+100 k=1 MoE Gate V10) Contract Suite."""
from __future__ import annotations

import base64
import hashlib
import json
from pathlib import Path

import numpy as np
import pytest


# ==============================================================================
# GATE V1: GF(2^8) Cauchy-Hadamard MDS + r=4 Erasure Recovery + GF(257) + 1,000 Delete/Repack (0 Leaks)
# ==============================================================================
def test_gate_v1_gf256_mds_involution_erasure_and_1000_slot_reclaim():
    import helm_fwsp_v2_primitives as V2P
    import helm_fwsp_neural_os as FNOS

    # 1. Exact H^2 = I over GF(2^8) for K in {4, 8, 16, 32, 64}
    for K in (4, 8, 16, 32, 64):
        H = V2P.get_gf256_basis_np(K, delta=K, seed=20261211 + K)
        H2 = V2P.gf256_matmul(H, H)
        assert np.array_equal(H2, np.eye(K, dtype=np.uint8)), f"H^2 != I for K={K}"

    # 2. Systematic MDS erasure recovery: erase r = 4 weight rows -> 100.000000% bit-exact self-healing!
    bank_mds = FNOS.FWSPNeuralAssetBank(block_keys=16, chunk_width=512, codec_mode="gf256_mds", parity_rows=4, pre_codec="none")
    payload_mds = hashlib.sha512(b"mds-r4-heal").digest() * 40  # 2,560 B
    bank_mds.compile_asset_fwsp_o4(
        asset_id="mds_asset",
        title="MDS r=4 Proof",
        kind="document",
        mime_type="application/octet-stream",
        raw_bytes=payload_mds,
        enforce_widget_valve=False,
    )
    # Corrupt 4 weight rows (0, 5, 11, 15) in column 0 to all-zeros!
    col_mat = bank_mds.columns[0]
    col_mat[[0, 5, 11, 15], :] = 0
    heal = bank_mds.heal_erased_weight_rows(0, [0, 5, 11, 15])
    assert heal["ok"] is True
    got_mds, rcpt_mds = bank_mds.recall_asset_fwsp("mds_asset", run_valve_audit=False)
    assert rcpt_mds.bit_exact_match is True and got_mds == payload_mds

    # 3. GF(257) involutory WHT + Base-257 2050/2048 packing exact round-trip
    raw_257 = hashlib.sha512(b"gf257-test").digest() * 40
    bank_257 = FNOS.FWSPNeuralAssetBank(block_keys=16, chunk_width=512, codec_mode="gf257_wht")
    bank_257.compile_asset_fwsp_o4(
        asset_id="g257_item",
        title="GF257 Test",
        kind="document",
        mime_type="application/octet-stream",
        raw_bytes=raw_257,
        enforce_widget_valve=False,
    )
    rec_257, rcpt_257 = bank_257.recall_asset_fwsp("g257_item", run_valve_audit=False)
    assert rcpt_257.bit_exact_match is True and rec_257 == raw_257

    # 4. 1,000 delete + repack cycles in a bounded K=16 GF(2^8) bank -> ZERO slot leaks!
    bank = FNOS.FWSPNeuralAssetBank(block_keys=16, chunk_width=256, codec_mode="gf256_mds")
    for i in range(1000):
        aid = f"cycle_{i}"
        payload = f"HELM-FWSP-V21-CYCLE-{i:04d}-".encode("utf-8") * 12
        bank.compile_asset_fwsp_o4(
            asset_id=aid,
            title=aid,
            kind="document",
            mime_type="text/plain",
            raw_bytes=payload,
            enforce_widget_valve=False,
        )
        got, rcpt = bank.recall_asset_fwsp(aid, run_valve_audit=False)
        assert rcpt.bit_exact_match is True and got == payload
        assert bank.delete_asset_fwsp_o4(aid)["ok"] is True
    st = bank.stats()
    assert st["free_slots_reclaimed_total"] >= 990
    assert st["asset_count"] == 0
    assert st["columns_allocated"] <= 2


# ==============================================================================
# GATE V2 & V9: Compressible (>=10x) & High-Entropy (<=1.02x) + 8-B Seed + AES-256-GCM
# ==============================================================================
def test_gate_v2_and_v9_storage_multiplier_8byte_seed_and_aes256_gcm(tmp_path: Path):
    import helm_fwsp_neural_os as FNOS

    html_app = (
        "<!doctype html><html><head><title>HELM App</title><style>"
        "body{background:#05080f;color:#e5edf7;font-family:Inter,sans-serif;}"
        ".card{padding:12px;border-radius:14px;background:rgba(15,23,42,.85);}"
        "</style></head><body>" + ("<div class='card'>HELM Neural OS Bit-Exact Widget</div>\n" * 400) + "</body></html>"
    ).encode("utf-8")
    rng = np.random.default_rng(987654321)
    media_bytes = rng.integers(0, 256, size=(65536,), dtype=np.uint8).tobytes()

    # v1 float32 vs v2.1 gf256_mds on 12 realistic HTML apps (Run #157/#164/#168 multi-asset manifest)
    b_v1 = FNOS.FWSPNeuralAssetBank(block_keys=16, chunk_width=4096, codec_mode="float32", pre_codec="none", pack_subchunks=False)
    b_v2 = FNOS.FWSPNeuralAssetBank(block_keys=16, chunk_width=4096, codec_mode="gf256_mds", pre_codec="auto", parity_rows=2)
    for k in range(12):
        app_k = html_app.replace(b"HELM App", f"HELM App #{k:02d}".encode("ascii"))
        b_v1.compile_asset_fwsp_o4(asset_id=f"app{k}", title=f"App {k}", kind="html_app", mime_type="text/html", raw_bytes=app_k, enforce_widget_valve=False)
        b_v2.compile_asset_fwsp_o4(asset_id=f"app{k}", title=f"App {k}", kind="html_app", mime_type="text/html", raw_bytes=app_k, enforce_widget_valve=False)
    s_v1 = b_v1.save_cartridge(tmp_path / "v1", "cart_v1")
    s_v2 = b_v2.save_cartridge(tmp_path / "v2", "cart_v2")

    # Gate V9: 8-byte seed persisted, H matrix OMITTED from .npz!
    with np.load(s_v2["npz_path"], allow_pickle=False) as z:
        assert "H" not in z.files, "8-byte seed must omit H matrix from v2 .npz cartridge!"
    assert Path(s_v1["npz_path"]).stat().st_size / float(Path(s_v2["npz_path"]).stat().st_size) >= 10.0

    b_v2_reloaded = FNOS.FWSPNeuralAssetBank.load_cartridge(Path(s_v2["manifest_path"]))
    rec_html, r_html = b_v2_reloaded.recall_asset_fwsp("app0", run_valve_audit=False)
    assert r_html.bit_exact_match is True and rec_html == html_app.replace(b"HELM App", b"HELM App #00")

    # High-entropy incompressible media: weight multiplier vs compressed <= 1.02x + exact byte-range!
    b_media = FNOS.FWSPNeuralAssetBank(block_keys=16, chunk_width=4096, codec_mode="gf256_mds", pre_codec="auto")
    b_media.compile_asset_fwsp_o4(asset_id="mp4_clip", title="Clip", kind="video", mime_type="video/mp4", raw_bytes=media_bytes, enforce_widget_valve=False)
    assert b_media.stats()["weight_multiplier_vs_compressed"] <= 1.02
    br_chunk, _br_meta = b_media.recall_byte_range("mp4_clip", 100, 1123)
    assert br_chunk == media_bytes[100:1124]

    # Gate V9: Optional AES-256-GCM (+28 B overhead) exact round-trip + wrong-key rejection!
    master_key = hashlib.sha256(b"wakil-sovereign-key-v21").digest()
    b_enc = FNOS.FWSPNeuralAssetBank(block_keys=16, chunk_width=4096, codec_mode="gf256_mds", confidential_key=master_key)
    b_enc.compile_asset_fwsp_o4(
        asset_id="secret_doc",
        title="Secret",
        kind="document",
        mime_type="text/plain",
        raw_bytes=b"Top-secret owner receipt 2026-12-11" * 20,
        enforce_widget_valve=False,
        confidential=True,
    )
    rec_s, r_s = b_enc.recall_asset_fwsp("secret_doc", run_valve_audit=False, confidential_key=master_key)
    assert r_s.bit_exact_match is True and b"Top-secret owner receipt" in rec_s
    with pytest.raises(Exception):
        b_enc.recall_asset_fwsp("secret_doc", run_valve_audit=False, confidential_key=hashlib.sha256(b"wrong-key").digest())


# ==============================================================================
# GATE V3: 100% Backward Compatibility With Existing /1 float32 Cartridges
# ==============================================================================
def test_gate_v3_legacy_v1_cartridge_backward_compat(tmp_path: Path):
    import helm_fwsp_neural_os as FNOS

    b_old = FNOS.FWSPNeuralAssetBank(block_keys=8, chunk_width=256, codec_mode="float32", pre_codec="none", pack_subchunks=False)
    sample = b"Legacy /1 float32 cartridge payload verification 2026"
    b_old.compile_asset_fwsp_o4(asset_id="leg1", title="Legacy", kind="document", mime_type="text/plain", raw_bytes=sample, enforce_widget_valve=False)
    saved = b_old.save_cartridge(tmp_path / "leg", "legacy_v1")

    reloaded = FNOS.FWSPNeuralAssetBank.load_cartridge(Path(saved["manifest_path"]))
    assert reloaded.codec_mode == "float32"
    got, rcpt = reloaded.recall_asset_fwsp("leg1", run_valve_audit=False)
    assert rcpt.bit_exact_match is True and got == sample


# ==============================================================================
# GATE V4 (CPU Contract): In-Place INT32 O4 Accel + Enforced NVMe Quota Unlink
# ==============================================================================
def test_gate_v4_int32_o4_accel_and_enforced_nvme_lru_eviction(tmp_path: Path):
    import helm_fwsp_o4_accel as OA
    import helm_fwsp_lru_stream_cache as LC

    payload = hashlib.sha512(b"gate-v4-o4").digest() * 2048  # 131,072 B
    res = OA.encode_decode_o4_exact(payload, prefer_engine="numpy")
    assert res["ok"] is True and res["bit_exact"] is True
    assert res["o4_accel_dtype"] == "int32"
    assert res["o4_accel_peak_vram_x"] <= 4.5
    gf = OA.encode_decode_gf256_mds_exact(payload)
    assert gf["ok"] is True and gf["bit_exact"] is True and gf["weight_multiplier"] == 1.0

    nvme_dir = tmp_path / "nvme_tier"
    cache = LC.FWSPLRUStreamCache(max_active_bytes=16384, max_nvme_bytes=12000, nvme_dir=nvme_dir, auto_size_vram=False)
    cache.stream_load("item_a", payload_bytes=b"A" * 5000, persist_nvme=True)
    big = cache.stream_load("item_huge", payload_bytes=b"H" * 20000, persist_nvme=True)
    assert big["ok"] is False and big["error"] == "item_exceeds_max_active_bytes"
    assert cache.status()["active_items_count"] == 1

    cache.stream_load("item_b", payload_bytes=b"B" * 5000, persist_nvme=True)
    r_c = cache.stream_load("item_c", payload_bytes=b"C" * 5000, persist_nvme=True)
    assert len(r_c["nvme_evicted"]) >= 1
    assert cache.status()["lru_nvme_used_bytes"] <= 12000
    assert len(list(nvme_dir.glob("*.bin"))) <= 2
    cache.release_all()
    assert cache.status()["lru_nvme_used_bytes"] == 0
    assert len(list(nvme_dir.glob("*.bin"))) == 0


# ==============================================================================
# GATE V5 & V9: ZipNN Lossless BF16 + C(K, M) Combinadic Masks + O(1) CapStore + Compressed Cold
# ==============================================================================
def test_gate_v5_v9_zipnn_combinadic_qwen8b_and_o1_memory_compact():
    import helm_fwsp_v2_primitives as V2P
    import helm_quiet_slot_surgeon as QSS
    import helm_memory_compact as HMC

    assert "Qwen/Qwen3-8B" in QSS.ALLOWLISTED_OPEN_MODELS
    assert QSS.ALLOWLISTED_OPEN_MODELS["Qwen/Qwen3-8B"]["exact_weight_budget"] == 798720

    rng = np.random.default_rng(42)
    cols = sorted(rng.choice(12288, size=195, replace=False).tolist())
    signs = [1 if (c % 2 == 0) else -1 for c in cols]
    packed = QSS.pack_quiet_slot_mask_combinadic(cols, 12288, signs=signs)
    assert packed["ok"] is True
    assert packed["savings_pct"] >= 34.0
    unpacked = QSS.unpack_quiet_slot_mask_combinadic(packed["blob"])
    assert unpacked["selected_cols"] == cols
    assert unpacked["signs"] == signs

    f32 = rng.normal(0.0, 0.02, size=(256, 256)).astype(np.float32)
    bf16_u16 = (f32.view(np.uint32) >> 16).astype(np.uint16)
    bf16_raw = bf16_u16.tobytes()
    z_info = V2P.zipnn_pack_bf16_bytes(bf16_raw, shape=(256, 256))
    assert z_info["compression_ratio"] >= 1.35, f"ZipNN ratio {z_info['compression_ratio']}x < 1.35x"
    restored, shape = V2P.zipnn_unpack_bf16_bytes(z_info["packed_bytes"])
    assert restored == bf16_raw and shape == (256, 256)

    st = HMC.RoleLinkedScoredCapStore(max_bytes=2000)
    for i in range(15):
        st.add(f"target_{i}", "fact", "user", f"2026-12-11T00:00:{i:02d}Z", f"Fact text number {i}", importance=0.5 + 0.02 * i, turn_id=i)
        exact_ref = len(json.dumps(list(st._records.values()), sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8"))
        assert st.total_bytes() == exact_ref

    sample_jsonl = "".join(json.dumps({"turn_id": i, "user_raw_text": f"Turn {i} factual payload about HELM OS."}) + "\n" for i in range(25)).encode("utf-8")
    comp_b, _codec = HMC.compress_cold_bytes(sample_jsonl)
    assert len(comp_b) < len(sample_jsonl) * 0.6
    assert HMC.read_cold_bytes(comp_b) == HMC.read_cold_bytes(sample_jsonl)


# ==============================================================================
# GATE V9 (HTTP 206 + Sovereign Visual Index) & GATE V10 (8+100 k=1 Nested MoE)
# ==============================================================================
def test_gate_v9_http206_and_gate_v10_nested_moe_router_and_forge(monkeypatch):
    from fastapi.testclient import TestClient
    import helm_nested_moe_router as MOE
    import helm_apprentice_forge as AF
    import helm_fwsp_neural_os as FNOS
    import helm_public_cloud_app as HPCA

    # 1. Sovereign Visual Index (~4,236 B compact Layer-2 representation + semantic search)
    vidx = FNOS.SovereignVisualIndex()
    vrec = vidx.index_asset(
        asset_id="movie_4k_01",
        title="4K Master Demo Sunset",
        thumb_bytes=b"\xFF\xD8\xFF" + (b"A" * 2045),
        cas_register="4K_MASTER|Sunset|3840x2160|5400s|s3://bucket/movie_4k_01.mp4",
    )
    assert 3500 <= int(vrec["total_index_bytes"]) <= 5000
    hits = vidx.semantic_search("Sunset 4K Demo", top_k=1)
    assert hits and hits[0]["asset_id"] == "movie_4k_01"

    # 2. Gate V10: Nested MoE 8 + 100 = 108 k=1 Router (W_g = 884,736 B BF16, relay, 0.0 wipe, Valve & Rule 5!)
    router = MOE.NestedMoEDeltaBrainRouter(hidden_dim=4096)
    st = router.telemetry()
    assert st["tier1_core_count"] == 8
    assert st["tier2_cold_count"] == 100
    assert st["total_specialists"] == 108
    assert st["w_g_bf16_bytes"] == 884_736
    assert st["active_k"] == 1

    # Specialist Relay: Coding (C2) -> Gaming (C4) -> UI/UX (C3) (< 10 ms, k=1 at every step, 0% Law 7C)
    relay = router.run_specialist_relay([
        ("Write a Python fullstack API backend engine", "C2"),
        ("Build a 3D WebGL shader physics game engine", "C4"),
        ("Morph the CSS glassmorphism layout and borderless pills", "C3"),
    ])
    assert relay["ok"] is True and relay["max_active_k_at_any_time"] == 1
    assert relay["law_7c_cross_interference_pct"] == 0.0
    assert [o["expert_id"] for o in relay["outputs"]] == ["C2", "C4", "C3"]

    # Valve & 5_MIND subordination MUST block 5_MIND or >5% sparsity
    dummy_bf16 = b"\x00\x3f" * 512
    blk_5m = router.store_delta_brain("C2", dummy_bf16, teacher_seat_id="qwen3_235b", touches_five_mind=True)
    assert blk_5m["ok"] is False
    blk_sp = router.store_delta_brain("C2", dummy_bf16, teacher_seat_id="qwen3_235b", sparsity_pct=8.5)
    assert blk_sp["ok"] is False

    # FWSP v2.1 Rule 5: Restrictive commercial weights (Kimi K3 / Qwen 3.8-Max) MUST be blocked;
    # Amazon Ergo 1.0 is cleared under the official Amazon Ergo Open-Weights License (Section 3 non-MaaS / research).
    for restricted in ("us.moonshotai.kimi-k3", "qwen3.8-max"):
        blk_lic = AF.forge_apprentice_skill(
            title="Restricted Teacher Attempt",
            summary="Should fail closed by Rule 5",
            artifact_payload="test payload",
            teacher_brain=restricted,
            persist_disk=False,
        )
        assert blk_lic["ok"] is False and blk_lic.get("blocked_by_license") is True

    # MIT / Apache-2.0 approved teacher (Z.AI GLM-5.4 MIT) MUST succeed end-to-end!
    ok_forge = AF.forge_apprentice_skill(
        title="GLM-5.4 MIT Verified Rust Skill",
        summary="Compiled under real TKSMetaValveController + GF(2^8) MDS + MoE binding",
        artifact_payload="fn exact_verify() -> bool { true }",
        teacher_brain="us.zai.glm-5.4",
        persist_disk=False,
    )
    assert ok_forge["ok"] is True
    assert ok_forge["capsule"]["gf256_mds_verified"] is True
    assert ok_forge["valve_receipt"]["reagents_allowed"] is True

    # Client-Isolated Delta Brain exact 0.0-residual wipe
    reg_c = router.register_specialist(expert_id="client_acme_01", name="Client Acme Sovereign", keywords=("acme", "sovereign"), confidential=True)
    assert reg_c["ok"] is True
    ckey = hashlib.sha256(b"acme-tenant-secret").digest()
    st_c = router.store_delta_brain("client_acme_01", dummy_bf16, teacher_seat_id="glm_5", confidential_key=ckey)
    assert st_c["ok"] is True
    wipe = router.wipe_client_delta_brain("client_acme_01")
    assert wipe["ok"] is True and wipe["max_residual"] == 0.0

    # 3. Live FastAPI endpoints: /api/fwsp_os/moe/status + /api/studio/cognitive_organs + HTTP 206 byte-range
    monkeypatch.setenv("HELM_PUBLIC_MODE", "1")
    monkeypatch.setenv("HELM_OWNER_APPROVAL_TOKEN", "stage-bc-test-token")
    client = TestClient(HPCA.app)
    r_moe = client.get("/api/fwsp_os/moe/status")
    assert r_moe.status_code == 200 and r_moe.json()["total_specialists"] == 108
    r_org = client.get("/api/studio/cognitive_organs")
    assert r_org.status_code == 200
    od = r_org.json()
    assert od["fwsp_v2"]["o4_accel_dtype"] == "int32"
    assert od["fwsp_v2"]["lora_store_dtype"] == "bfloat16"
    assert od["nested_moe"]["router_wg_bytes"] == 884736

    assert client.post("/api/fwsp_os/vault/multipart/init", json={"filename": "4k.mp4", "total_bytes": 104_857_600}).status_code in (401, 403)
    r_mp = client.post(
        "/api/fwsp_os/vault/multipart/init",
        headers={"X-HELM-Owner-Token": "stage-bc-test-token"},
        json={"filename": "4k.mp4", "total_bytes": 104_857_600},
    )
    assert r_mp.status_code == 200 and r_mp.json()["ok"] is True

    sample_clip = b"HELM-4K-LOSSLESS-HTTP206-BYTES-" * 64
    r_up = client.post(
        "/api/fwsp_os/vault/action",
        headers={"X-HELM-Owner-Token": "stage-bc-test-token"},
        json={
            "action": "file_media",
            "title": "HTTP206 Proof Clip",
            "data_url": "data:video/mp4;base64," + base64.b64encode(sample_clip).decode("ascii"),
            "mime_type": "video/mp4",
        },
    )
    assert r_up.status_code == 200 and r_up.json().get("ok") is True
    iid = r_up.json()["item"]["item_id"]
    r_206 = client.get(
        f"/api/fwsp_os/vault/media/{iid}",
        headers={"X-HELM-Owner-Token": "stage-bc-test-token", "Range": "bytes=0-30"},
    )
    assert r_206.status_code == 206
    assert r_206.headers.get("accept-ranges") == "bytes"
    assert r_206.headers.get("content-range") == f"bytes 0-30/{len(sample_clip)}"
    assert r_206.content == sample_clip[:31]
