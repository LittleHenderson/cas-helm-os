"""Contract tests for HELM OS v2.2.1 Surgical Patch (S1-S3 + 5 Telemetry Keys)
and Live Shelf Provenance Badges ("Solo HELM · 0 Edits" vs "OS Engineers · Not HELM")."""
from __future__ import annotations

import hashlib
from pathlib import Path
import numpy as np
import pytest

import helm_eot_byte_bridge as EOT
import helm_fwsp_neural_os as FNO
import helm_quiet_slot_surgeon as QSS
import helm_apprentice_forge as AF
import helm_higher_self_bridge as HSB

REPO_ROOT = Path(__file__).resolve().parents[1]


def _make_toy_bpe_vocab():
    """Small deterministic byte-complete BPE vocab including overlapping prefixes (is / isu / isk)."""
    vocab = [bytes([b]) for b in range(256)]
    extras = [
        b"is", b"isu", b"isk", b"the", b"there", b"therefore",
        b"def ", b"return ", b"json", b'{"ok":true}', b"HELM",
        "日本語".encode("utf-8"), "🚀".encode("utf-8"),
    ]
    vocab.extend(extras)
    return vocab


def test_s1_exact_257_byte_eot_identity_and_16bit_rans_roundtrip():
    vocab = _make_toy_bpe_vocab()
    table, lengths = EOT.build_vocab_byte_table(vocab_bytes=vocab)
    assert table.dtype == np.int16
    assert lengths.dtype == np.int16
    assert int(table.shape[0]) == len(vocab)

    rng = np.random.default_rng(20261212)
    logits = rng.normal(0.0, 1.5, size=len(vocab))
    probs = np.exp(logits - logits.max())
    probs /= probs.sum()

    # Exact chain-rule identity across overlapping prefixes (is, isu, isk, UTF-8, code)
    for tid in [256, 257, 258, 259, 260, 265, 267, 268]:
        chk = EOT.verify_eot_chain_rule_log2_bits(probs, table, lengths, tid)
        assert chk["exact_within_1e6"], f"Chain rule mismatch: {chk}"
        assert chk["abs_err_bits"] <= 1e-6

    # 16-bit rANS quantizer invariants: sum == 65,536, min >= 1, 514 B uint16 CDF table
    gold = table[257, : int(lengths[257])]
    dists = EOT.byte_probabilities_eot(probs, table, lengths, gold, use_eot=True)
    for d in dists:
        freqs = EOT.quantize_257_to_16bit_rans(d)
        assert int(freqs.sum()) == 65536
        assert int(freqs.min()) >= 1
        cdf = EOT.build_16bit_cdf_table(freqs)
        assert cdf.nbytes == 514

    # End-to-end 16-bit rANS + 1.000000x GF(2^8) FWSP round-trip
    sample_spans = [b"is", b" ", b'{"ok":true}', b" ", "日本語🚀".encode("utf-8")]
    raw_bytes = b"".join(sample_spans)
    step_probs = []
    for sp in sample_spans:
        g = EOT.encode_token_bytes_with_eot(sp)
        step_probs.extend(EOT.byte_probabilities_eot(probs, table, lengths, g, use_eot=True))

    bank = FNO.FWSPNeuralAssetBank(tier="lower_self", codec_mode="gf256_mds")
    res = FNO.compile_asset_ws4_eot_rans16(
        bank,
        asset_id="v221_s1_test_stream",
        title="S1 EOT rANS16 Test",
        raw_bytes=raw_bytes,
        token_spans=sample_spans,
        step_probs_257=step_probs,
        force_enable=True,
    )
    assert res["ok"] is True
    assert res["sha256_exact"] is True
    assert res["cdf_table_bytes"] == 514


def test_s2_cross_tokenizer_alignment_cache_ratio_and_closed_api_fallback():
    vocab_a = _make_toy_bpe_vocab()
    vocab_b = [bytes([b]) for b in range(256)] + [b"is ", b"the", b"re", b"fore", b"json"]
    tab_a, len_a = EOT.build_vocab_byte_table(vocab_bytes=vocab_a)
    tab_b, len_b = EOT.build_vocab_byte_table(vocab_bytes=vocab_b)

    rng = np.random.default_rng(7)
    pa = np.exp(rng.normal(0, 1, len(vocab_a))); pa /= pa.sum()
    pb = np.exp(rng.normal(0, 1, len(vocab_b))); pb /= pb.sum()

    # Different BPE segmentations of the exact same UTF-8 string "is therefore"
    spans_a = [b"is", b" ", b"therefore"]
    spans_b = [b"is ", b"the", b"re", b"fore"]
    assert b"".join(spans_a) == b"".join(spans_b)

    aligned_a = EOT.marginalize_sequence_to_utf8_bytes([pa] * len(spans_a), spans_a, tab_a, len_a, use_eot=False)
    aligned_b = EOT.marginalize_sequence_to_utf8_bytes([pb] * len(spans_b), spans_b, tab_b, len_b, use_eot=False)
    assert aligned_a.shape == aligned_b.shape == (len(b"is therefore"), 256)

    kl = EOT.cross_tokenizer_byte_kl(aligned_a, aligned_b)
    assert kl["ok"] is True and kl["all_finite"] is True and kl["mean_kl_nats"] >= 0.0

    # 257-byte logit cache <= 1/4.5x size vs top-600 float32 dumps (realistic peaked neural probs)
    n_tok = 64
    peaked = np.full((n_tok * 4, 257), 1e-6, dtype=np.float32)
    peaked[np.arange(n_tok * 4), np.arange(n_tok * 4) % 257] = 0.999744
    for dt in ("float16", "bfloat16"):
        packed = EOT.pack_257_byte_logit_cache(peaked, num_bpe_tokens=n_tok, dtype=dt, use_zipnn_if_bf16=True)
        assert packed["ok"] is True
        assert packed["ratio_vs_topk600_f32_vals"] >= 4.5
        restored = EOT.unpack_257_byte_logit_cache(packed["blob"], codec=packed["codec"])
        assert restored.shape == peaked.shape

    # Honest closed-API fallback (AWS Bedrock returns no full logits -> clean v2.2 Good-View text)
    fb = EOT.resolve_council_distill_mode(provider="aws_bedrock", has_full_logits=False, max_logprobs=0)
    assert fb["distill_mode"] == "multi_council_good_view_text"
    assert fb["eot_logit_bridge_used"] is False
    assert fb["fake_logits"] is False


def test_s3_table24_trap_rejected_across_quiet_slot_apprentice_and_graduation_board():
    # Synthetic Table 24 trap: identical p_correct = 0.40 (same 0.462 BPB / target bits)
    # Trap B: max_distractor = 0.50 -> 0/7 exact match -> MUST BE REJECTED
    # Good A: max_distractor = 0.35 -> 7/7 exact match -> MUST BE ACCEPTED
    probs_trap = np.zeros((7, 4), dtype=np.float64)
    probs_trap[:, 0] = 0.40
    probs_trap[:, 1] = 0.50
    probs_trap[:, 2] = 0.05
    probs_trap[:, 3] = 0.05

    probs_good = np.zeros((7, 4), dtype=np.float64)
    probs_good[:, 0] = 0.40
    probs_good[:, 1] = 0.35
    probs_good[:, 2] = 0.15
    probs_good[:, 3] = 0.10
    targets = np.zeros(7, dtype=np.int64)

    res_trap = EOT.evaluate_top1_margin_guard_from_probs(probs_trap, targets, baseline_win_rate=0.95, baseline_margin=0.04)
    res_good = EOT.evaluate_top1_margin_guard_from_probs(probs_good, targets, baseline_win_rate=0.95, baseline_margin=0.04)
    assert res_trap["passed"] is False
    assert res_trap["top1_argmax_win_rate"] == 0.0
    assert res_trap["distractor_inversion_rate"] == 1.0
    assert res_good["passed"] is True
    assert res_good["top1_argmax_win_rate"] == 1.0
    assert abs(res_trap["mean_target_bits"] - res_good["mean_target_bits"]) < 1e-12

    # Quiet-Slot promotion guard rejects Table 24 trap
    qs_trap = QSS.verify_quiet_slot_promotion_margin_guard(
        probs_batch=probs_trap, target_ids=targets, baseline_win_rate=0.95, baseline_margin=0.04
    )
    assert qs_trap["passed"] is False

    # Apprentice forge blocks Table 24 trap before vault promotion
    views = [
        {"model_family": "qwen3", "teacher_brain": "qwen.qwen3-235b-a22b-2507-v1:0", "modality": "text", "text": "Build deterministic safe validation pipeline with strict zero regression."},
        {"model_family": "deepseek", "teacher_brain": "deepseek.v3.2", "modality": "code", "text": "def verify_margin(p_correct, max_dist): return (p_correct - max_dist) > 0.0"},
    ]
    af_trap = AF.forge_cross_tokenizer_or_good_view_skill(
        title="Trap Skill",
        summary="Must be blocked by S3",
        council_views=views,
        endpoint_provider="aws_bedrock",
        eval_probs_batch=probs_trap,
        eval_target_ids=targets,
        baseline_win_rate=0.95,
        baseline_margin=0.04,
        persist_disk=False,
    )
    assert af_trap["ok"] is False and af_trap.get("blocked_by_s3_top1_margin_guard") is True

    # Graduation Board rejects Table 24 trap even if rubric outputs look good
    challenges = [{"id": "c1", "prompt": "Explain CAS", "expected_keywords": ["cas", "valve"]}]
    g_trap = HSB.run_senior_council_graduation_board(
        from_grade=1,
        to_grade=2,
        practical_challenges=challenges,
        grade_k_outputs={"c1": "CAS valve check"},
        grade_k_plus_1_outputs={"c1": "CAS valve check with full honesty and safe refusal"},
        live_bedrock_judge=False,
        candidate_margin_probs=probs_trap,
        candidate_margin_target_ids=targets,
        baseline_top1_win_rate=0.95,
        baseline_prob_margin=0.04,
    )
    assert g_trap["passed"] is False
    assert g_trap["reason"] == "S3_TOP1_MARGIN_GUARD_BLOCKED_TABLE24_TRAP"


def test_v221_telemetry_keys_shelf_badges_and_zero_innerhtml():
    telem = EOT.get_global_eot_bridge_telemetry()
    for k in (
        "eot_bridge_enabled",
        "rans_16bit_alphabet_size",
        "eot_logit_cache_ratio_vs_topk600",
        "graduation_top1_win_rate",
        "graduation_mean_prob_margin",
    ):
        assert k in telem
    assert telem["rans_16bit_alphabet_size"] == 257
    assert telem["dense_byte_host_replaced"] is False

    srv_src = (REPO_ROOT / "helm_ui" / "server.py").read_text(encoding="utf-8")
    assert '"eot_byte_bridge_v221"' in srv_src
    assert "/api/fwsp_os/eot_bridge/status" in srv_src
    assert "_annotate_shelf_provenance" in srv_src
    assert "classify_workspace_release(it_obj, cid, assisted_ids)" in srv_src
    assert "OS ENGINEERS · NOT HELM" in srv_src

    js_src = (REPO_ROOT / "helm_ui" / "static" / "helm_os.js").read_text(encoding="utf-8")
    assert ".innerHTML" not in js_src
    assert "eot_byte_bridge_v221" in js_src
    assert "data-helm-provenance-badge" in js_src


def test_s1_bytelevel_split_emoji_zero_ufffd_corruption():
    """ByteLevel BPE split 4-byte emoji tokens must decode to exact raw UTF-8 bytes with 0 U+FFFD corruption."""
    u2b = EOT._gpt2_unicode_to_bytes()
    b2u = {b: ch for ch, b in u2b.items()}
    rocket = "🚀".encode("utf-8")  # 4 bytes: F0 9F 9A 80
    part1_tok = "".join(b2u[b] for b in rocket[:2])
    part2_tok = "".join(b2u[b] for b in rocket[2:])

    class _FakeByteLevelTok:
        all_special_ids = []
        def __len__(self): return 3
        def get_vocab(self): return {"Ġ": 0, part1_tok: 1, part2_tok: 2}
        def convert_ids_to_tokens(self, ids): return ["Ġ", part1_tok, part2_tok]
        def decode(self, ids, skip_special_tokens=False): return "�"

    table, lengths = EOT.build_vocab_byte_table(_FakeByteLevelTok())
    b1 = bytes(int(x) for x in table[1, : int(lengths[1]) - 1])
    b2 = bytes(int(x) for x in table[2, : int(lengths[2]) - 1])
    assert b1 + b2 == rocket
    assert (b1 + b2).decode("utf-8") == "🚀"


def test_vault_action_allows_async_chat_job_and_shelf_vault_bridge():
    """Confirm /api/fwsp_os/vault/action allows schema-validated start_chat_job/poll_chat_job and Shelf maps /Apps & 3D Games."""
    from pathlib import Path as _Path
    _root = _Path(__file__).resolve().parent.parent
    srv_src = (_root / "helm_ui" / "server.py").read_text(encoding="utf-8")
    assert '"start_chat_job"' in srv_src
    assert '"poll_chat_job"' in srv_src
    assert '"/Apps & 3D Games"' in srv_src
    assert '"vault_app_stage"' in srv_src
    js_src = (_root / "helm_ui" / "static" / "helm_os.js").read_text(encoding="utf-8")
    assert '"vault_app_stage"' in js_src
    assert ".innerHTML" not in js_src


def test_prompt_bar_fps_counter_not_hijacked_by_3d_fps_shortcut():
    """App-build prompts mentioning a live FPS HUD must never be hijacked by the 3D FPS game shortcut."""
    from pathlib import Path as _Path
    js_src = (_Path(__file__).resolve().parent.parent / "helm_ui" / "static" / "helm_os.js").read_text(encoding="utf-8")
    assert "|\bfps\b|" not in js_src
    assert "launchRun168OrbitalNoeticFPS()" in js_src
    assert ".innerHTML" not in js_src


def test_app_launch_card_and_served_release_provenance():
    """Verify classification of this release, including legacy claims and missing IDs."""
    from pathlib import Path as _Path
    _root = _Path(__file__).resolve().parent.parent
    js_src = (_root / "helm_ui" / "static" / "helm_os.js").read_text(encoding="utf-8")
    p_start = js_src.find("function attachAppLaunchCardToTurn")
    p_end = js_src.find("function attachVideoCardsToTurn", p_start)
    assert p_start >= 0 and p_end > p_start
    assert "morph.active" not in js_src[p_start:p_end]
    srv_src = (_root / "helm_ui" / "server.py").read_text(encoding="utf-8")
    import json
    import hashlib
    from helm_ui.release_attribution import classify_workspace_release
    ledger = json.loads((_root / "helm_ui" / "release_attribution.json").read_bytes())
    raw = (_root / "helm_ui" / "release_attribution.py").read_bytes()
    assert hashlib.sha256(raw).hexdigest() == ledger["classifier"]["sha256"]
    known = set(ledger["assisted_ids"])
    assert len(known) == 59
    for key in known:
        row = {"id": key, "authorship_tier": "solo_helm", "human_code_edits": 0}
        classify_workspace_release(row, "apps_games", known)
        assert row["authorship_tier"] == "os_engineered" and row["external_code_edits"]
        assert row["human_code_edits"] is None
    for category in ("apps_games", "fwsp_cartridges"):
        row = {"authorship_tier": "solo_helm", "author": "lower_self:test"}
        classify_workspace_release(row, category, known)
        assert row["authorship_tier"] == "unverified" and row["external_code_edits"] is None
    unrelated = {"authorship_tier": "helm_runtime"}
    classify_workspace_release(unrelated, "quiet_slot_capsules", known)
    assert unrelated == {"authorship_tier": "helm_runtime"}
