"""FWSP v2.2 Platonic Nested Neural OS (Gates V11-V13) + Zero-Overlap Browser / Orb Retraction Tests."""
from __future__ import annotations

import math
from pathlib import Path

import numpy as np
from fastapi.testclient import TestClient

REPO = Path(__file__).resolve().parents[1]


def test_browser_zero_overlap_and_smooth_orb_retraction_contracts():
    html = (REPO / "helm_ui" / "static" / "helm_os.html").read_text(encoding="utf-8")
    js = (REPO / "helm_ui" / "static" / "helm_os.js").read_text(encoding="utf-8")
    assert ".innerHTML" not in js
    assert "Owner sign-in" not in js
    assert 'data-helm-backdrop="1"' in html
    assert "body.helm-modal-open #txUnifiedGrid" in html
    assert "body.helm-browser-open #orbBtn.orb-stage" in html
    assert "#v5eModal.helm-browser-modal.open" in html
    assert "function syncV5eModalState" in js
    assert "platonic_jepa_v22" in js

    import helm_cognitive_os_loop as COG
    repaired = COG._repair_and_expand_os_ui_css(
        "#v5eModal { position: fixed !important; right: 0 !important; width: 68% !important; }",
        "move browser right",
    )
    assert "HELM Structural Anti-Overlap Guard" in repaired
    assert "body.helm-modal-open #txUnifiedGrid" in repaired


def test_v22_gate_v11_orthogonal_procrustes_cls_mean_patch_8frame_video_and_gf256_cartridge(tmp_path: Path):
    import helm_procrustes_rotation as PR
    import helm_platonic_jepa_hub as PJH

    rng = np.random.default_rng(12345)
    # True underlying semantic world states (1200 anchor pairs in 768-dim hub, observed via 1536-dim CLS+mean-patch)
    n_train, n_test, d_hub, d_vis = 1200, 120, 128, 256
    # Build random orthonormal ground-truth projection (d_hub x d_vis)
    q_gt, _ = np.linalg.qr(rng.standard_normal((d_vis, d_hub)))
    q_gt = q_gt.T.astype(np.float32)  # (d_hub, d_vis)

    x_cls_tr = rng.standard_normal((n_train, 128)).astype(np.float32)
    x_patch_tr = rng.standard_normal((n_train, 128)).astype(np.float32) * 5.0  # different RMS scale
    x_vis_tr = PR.concat_unit_rms_features(x_cls_tr, x_patch_tr)
    y_hub_tr = (x_vis_tr @ q_gt.T) + 0.05 * rng.standard_normal((n_train, d_hub)).astype(np.float32)

    rec = PR.fit_orthonormal_procrustes(x_vis_tr, y_hub_tr, rotation_name="test_dino_q", source_modality="dinov2_cls_mean")
    assert rec.orthogonality_err_frob < 1e-5
    assert rec.anchor_pairs_count == n_train
    assert abs(rec.sigma_matched - math.sqrt(max(rec.cos_val, 1e-4) ** -2 - 1.0)) < 1e-6

    # Save Q into real 1.000000x GF(2^8) FWSP cartridge (< 4,194,304 B) and reload bit-exact!
    saved = PR.save_procrustes_cartridge_gf256(rec, tmp_path / "q_cart")
    assert saved["ok"] is True
    assert saved["under_4mib_gate_v11"] is True
    assert saved["npz_bytes"] < 4_194_304
    reloaded, rcpt = PR.load_procrustes_cartridge_gf256(Path(saved["manifest_path"]), saved["asset_id"])
    assert rcpt["bit_exact_match"] is True
    assert rcpt["orthogonality_err_frob"] < 1e-5
    assert np.allclose(reloaded.Q, rec.Q, atol=1e-6)

    # 8-frame mean video index beats single noisy middle frame (Theorem 3) & evicts VRAM to 0 B!
    hub = PJH.PlatonicJEPAHub(params_m=109, hub_dim=d_hub)
    hub.register_rotation(rec)
    true_cls = rng.standard_normal((128,)).astype(np.float32)
    true_patch = rng.standard_normal((128,)).astype(np.float32)
    true_hub = hub.project_visual_features(true_cls, true_patch, rotation_name="test_dino_q")
    noisy_cls = [true_cls + 0.55 * rng.standard_normal((128,)).astype(np.float32) for _ in range(16)]
    noisy_patch = [true_patch + 0.55 * rng.standard_normal((128,)).astype(np.float32) for _ in range(16)]
    mid_single = hub.project_visual_features(noisy_cls[8], noisy_patch[8], rotation_name="test_dino_q")
    idx_res = hub.index_4k_video_layer2("vid_4k_01", noisy_cls, noisy_patch, rotation_name="test_dino_q")
    assert idx_res["ok"] is True
    assert idx_res["frames_averaged"] == 8
    assert idx_res["vision_vram_after_evict_bytes"] == 0
    assert idx_res["lossless_4k_master_touched"] is False
    cos_8frame = float(np.dot(hub.visual_index_entries["vid_4k_01"]["vector"], true_hub))
    cos_single = float(np.dot(mid_single, true_hub))
    assert cos_8frame > cos_single

    # CLS + mean patch beats CLS-only on held-out retrieval when signal lives across both halves
    cls_only_q = PR.fit_orthonormal_procrustes(x_cls_tr, y_hub_tr, rotation_name="cls_only")
    x_cls_te = rng.standard_normal((n_test, 128)).astype(np.float32)
    x_patch_te = rng.standard_normal((n_test, 128)).astype(np.float32) * 5.0
    x_vis_te = PR.concat_unit_rms_features(x_cls_te, x_patch_te)
    y_te = PR._to_np_f32(x_vis_te @ q_gt.T)
    y_te = y_te / np.linalg.norm(y_te, axis=-1, keepdims=True)
    cos_both = float(np.mean(np.sum(PR.apply_procrustes_rotation(x_vis_te, rec) * y_te, axis=-1)))
    cos_cls = float(np.mean(np.sum(PR.apply_procrustes_rotation(x_cls_te, cls_only_q) * y_te, axis=-1)))
    assert cos_both > cos_cls


def test_v22_gate_v12_nuisance_free_multimodal_wg_router_and_unity_eye_visual_leaf():
    import helm_procrustes_rotation as PR
    import helm_platonic_jepa_hub as PJH
    import helm_nested_moe_router as MOE
    import helm_eye_act as EYE

    # 1. Mean-pool causal fallback beats last-token when trailing token is punctuation/filler nuisance
    rng = np.random.default_rng(77)
    signal = rng.standard_normal((1, 1, 64)).astype(np.float32)
    seq_a = np.concatenate([np.repeat(signal, 7, axis=1) + 0.05 * rng.standard_normal((1, 7, 64)), rng.standard_normal((1, 1, 64)) * 3.0], axis=1).astype(np.float32)
    seq_b = np.concatenate([np.repeat(signal, 7, axis=1) + 0.05 * rng.standard_normal((1, 7, 64)), rng.standard_normal((1, 1, 64)) * 3.0], axis=1).astype(np.float32)
    mp_a = PR.mean_pool_causal_embeddings(seq_a)[0]
    mp_b = PR.mean_pool_causal_embeddings(seq_b)[0]
    lt_a = seq_a[0, -1] / np.linalg.norm(seq_a[0, -1])
    lt_b = seq_b[0, -1] / np.linalg.norm(seq_b[0, -1])
    assert float(np.dot(mp_a, mp_b)) > float(np.dot(lt_a, lt_b))

    # 2. 108-prototype multimodal W_g router (165,888 B BF16) routes slang/paraphrase pairs AND screenshots consistently
    router = MOE.NestedMoEDeltaBrainRouter()
    hub = PJH.get_global_platonic_jepa_hub()
    paraphrase_pairs = [
        ("make the ui borderless glass transparent pills", "yo bro give my pills that transparent glass vibe"),
        ("build a 3d webgl shader game engine", "pls make a super quick 3d fps game shader rn"),
        ("audit xss and ssrf security vulnerabilities with lantern", "hey check my app for hack vuln xss ssrf"),
    ]
    matches = 0
    for formal, slang in paraphrase_pairs:
        r1 = router.route_multimodal_query(formal, platonic_hub=hub)
        r2 = router.route_multimodal_query(slang, platonic_hub=hub)
        assert r1["w_g_platonic_bf16_bytes"] == 108 * 768 * 2
        if r1["selected_expert_id"] == r2["selected_expert_id"]:
            matches += 1
    assert matches == len(paraphrase_pairs)

    # Screenshot projected directly via orthogonal Q routes cleanly into C3 (UI/UX)
    c3_vec = hub.encode_text("UI/UX Self-Morphing Designer css borderless glass transparent pills layout")
    r_img = router.route_multimodal_query("", image_cls_vec=c3_vec, platonic_hub=hub)
    assert r_img["input_modality"] == "image_via_procrustes_q"
    assert r_img["selected_expert_id"] == "C3"

    # 3. Unity Eye 6th Visual Semantic Leaf separates genuine morphs from 0-pixel phantom claims (0/3 phantoms!)
    intent_v = hub.encode_text("make browser pills borderless transparent glass")
    before_v = hub.encode_text("dark opaque solid thick borders box")
    for _ in range(3):
        phantom = EYE.evaluate_visual_semantic_leaf(
            before_visual_vec=before_v,
            after_visual_vec=before_v,
            user_intent_text="make browser pills borderless transparent glass",
            before_pixel_sha256="aaa111",
            after_pixel_sha256="aaa111",
            platonic_hub=hub,
        )
        assert phantom["passed"] is False
        assert "BLOCKED_ZERO_PIXEL_PHANTOM_CLAIM" in phantom["blocking_reasons"]

    genuine = EYE.evaluate_visual_semantic_leaf(
        before_visual_vec=before_v,
        after_visual_vec=intent_v,
        user_intent_text="make browser pills borderless transparent glass",
        before_pixel_sha256="aaa111",
        after_pixel_sha256="bbb222",
        platonic_hub=hub,
    )
    assert genuine["passed"] is True
    assert genuine["cos_delta"] > 0.25

    # 4. Optional MBR Consensus Decoding picks the highest consensus candidate
    mbr = EYE.rerank_visual_descriptions_mbr([
        "transparent borderless browser modal with glowing orb in lower left",
        "transparent borderless browser modal with glowing orb in lower left corner",
        "transparent borderless browser modal with orb retracted to lower left",
        "unrelated random toaster banana spaceship",
    ])
    assert mbr["ok"] is True
    assert "browser modal" in mbr["best_text"]


def test_v22_gate_v13_multi_council_good_view_sigreg_and_cross_grade_portability():
    import helm_platonic_jepa_hub as PJH
    import helm_apprentice_forge as AF
    import helm_public_cloud_app as HPCA

    # 1. Table 7 Anti-Paraphrase Rule MUST block single-LLM paraphrases
    bad_single = AF.forge_multi_council_good_view_skill(
        title="Bad Single-LLM Paraphrase",
        summary="Should be rejected by Table 7",
        council_views=[
            {"model_family": "qwen", "teacher_brain": "qwen3_235b", "modality": "text", "text": "View one of the same sentence."},
            {"model_family": "qwen", "teacher_brain": "qwen3_235b", "modality": "text", "text": "Paraphrase two from the same LLM family."},
        ],
    )
    assert bad_single["ok"] is False
    assert bad_single["blocked_by_table7_anti_paraphrase"] is True

    # 2. Unsafe SIGReg lr >= 5e-4 or lambda = 0.02 MUST be blocked
    bad_lr = AF.forge_multi_council_good_view_skill(
        title="Bad Unsafe LR",
        summary="Should be blocked",
        council_views=[
            {"model_family": "qwen", "teacher_brain": "qwen3_235b", "modality": "text", "text": "Clean architectural view from Qwen family."},
            {"model_family": "deepseek", "teacher_brain": "deepseek.v3.2", "modality": "text", "text": "Independent mathematical view from DeepSeek family."},
        ],
        lr=5e-4,
    )
    assert bad_lr["ok"] is False
    assert bad_lr["blocked_by_sigreg_guard"] is True

    # 3. Valid Multi-Council Good-View Distillation (2+ families, trimmed spans, clip=1.0, lr=1e-4, lambda=0.01) PASSES!
    good_gv = AF.forge_multi_council_good_view_skill(
        title="Platonic Cross-Modal Multi-Council Skill",
        summary="Independent Qwen3-235B (Apache-2.0) + DeepSeek V3.2 (MIT) world-state views.",
        council_views=[
            {"model_family": "qwen", "teacher_brain": "qwen.qwen3-235b-a22b-2507-v1:0", "modality": "text", "text": "Orthogonal Procrustes rotation Q aligns DINOv2 CLS plus mean patch into frozen Platonic JEPA space with zero MLP degradation."},
            {"model_family": "deepseek", "teacher_brain": "deepseek.v3.2", "modality": "text", "text": "Using global batch normalized SIGReg lambda 0.01 with 50-100 percent global and 15-50 percent local trimmed views avoids representation collapse."},
        ],
        target_expert_id="C5",
        lr=1e-4,
        grad_clip=1.0,
        sigreg_lambda=0.01,
    )
    assert good_gv["ok"] is True
    assert good_gv["good_view_validation"]["mode"] == "multi_council_independent_families"
    assert any(t["license_tag"] == "Apache-2.0" for t in good_gv["license_tags"])
    assert any(t["license_tag"] == "MIT" for t in good_gv["license_tags"])

    # 4. Cross-grade Q swap preserves 100.000000% of vaulted 4K / CubeOsc indexes with 0 re-embedding!
    rng = np.random.default_rng(999)
    hub = PJH.PlatonicJEPAHub(params_m=109, hub_dim=128)
    for i in range(10):
        v = rng.standard_normal((128,)).astype(np.float32)
        hub.pin_memory_vector(f"cube_{i}", v, kind="cube_osc")
    q_host, _ = np.linalg.qr(rng.standard_normal((256, 128)))
    x_new = rng.standard_normal((1024, 256)).astype(np.float32)
    y_hub = (x_new @ q_host).astype(np.float32)
    swap = hub.graduate_host_grade_with_rotation(
        old_host_model="Qwen/Qwen3-8B",
        new_host_model="Qwen/Qwen4-35B-A3B",
        anchor_X_new=x_new,
        anchor_Y_hub=y_hub,
    )
    assert swap["ok"] is True
    assert swap["assets_re_embedded"] == 0
    assert swap["pinned_memories_preserved"] == 10
    assert swap["orthogonality_err_frob"] < 1e-5
    assert swap["fit_ms"] < 2000.0

    # 5. Workstream 7 v2.2 telemetry endpoint returns all 8 exact required keys!
    client = TestClient(HPCA.app)
    r = client.get("/api/fwsp_os/platonic_jepa/status")
    assert r.status_code == 200
    d = r.json()
    for key in (
        "platonic_jepa_loaded",
        "platonic_jepa_params_m",
        "procrustes_rotations_loaded",
        "procrustes_orthogonality_err_frob",
        "router_embedding_backend",
        "unity_eye_visual_cos_mean",
        "video_index_frames_averaged",
        "good_view_distill_rho",
    ):
        assert key in d, f"Missing WS 7 v2.2 telemetry key: {key}"


def test_platonic_jepa_v22_forwarded_in_organ_keys():
    """App Runner /api/studio/cognitive_organs MUST forward platonic_jepa_v22 so Organs drawer shows LOADED."""
    srv_src = (Path(__file__).resolve().parents[1] / "helm_ui" / "server.py").read_text(encoding="utf-8")
    assert '"platonic_jepa_v22"' in srv_src
