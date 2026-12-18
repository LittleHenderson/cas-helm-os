"""Synthetic test cases. No online models and no trainable live weights."""
from pathlib import Path
import json
import subprocess
import sys

import pytest
import helm_three_strike_council_loop as loop
from helm_learning_evidence import TRACKS

TASK = dict(domain="canvas", task_spec="isolated test")
FP = loop.compute_task_fingerprint(**TASK)


def engine(root, examiner=None):
    return loop.ThreeStrikeCouncilEscalator(root, independent_examiner=examiner)


def seed(worker, *, task=TASK, trainer=None, verifier=None):
    for _ in range(3):
        worker.record_attempt(**task, passed=False, failure_reason="test failure")
    return worker.escalate_and_absorb(
        **task, failure_history=["1", "2", "3"], verifier_fn=verifier or (lambda text: {"ok": True}),
        council_fn=lambda seat, *_: dict(seat_id=seat, text="Synthetic case", ok=True, fallback_used=True,
                                         model_id="different-model"),
        qss_trainer_fn=trainer)


def fresh_check(root, fp, expect1, expect2):
    # An empty Python interpreter must recover strictly from the persisted bank.
    code = """
import sys
from pathlib import Path
from helm_three_strike_council_loop import ThreeStrikeCouncilEscalator
e = ThreeStrikeCouncilEscalator(Path(sys.argv[1]))
for index, read in enumerate((e.recall_track1_cartridge, e.recall_track2_direct_neural)):
    r = read(sys.argv[2])
    actual = r['sha256'] if r else 'absent'
    if actual != sys.argv[3+index]:
        raise ValueError('unexpected recovery for bank '+str(index))
"""
    subprocess.run([sys.executable, "-B", "-c", code, str(root), fp, expect1, expect2],
                   cwd=Path(__file__).resolve().parents[1], check=True, timeout=45)


def test_scoped_consultation_cannot_schedule_training_or_hide_model_substitution(tmp_path, monkeypatch):
    monkeypatch.delenv("HELM_OPT1_S3_BUCKET", raising=False)
    worker = engine(tmp_path)
    requested = []

    def consult(seat, *_):
        requested.append(seat)
        return dict(ok=True, text="Only a test record", seat_id=seat, model_id="deepseek-flash",
                    transport="deepseek_direct", approved_for_training=True)

    options = dict(**TASK, failure_history=["1", "2", "3"], force_without_three_strikes=True,
                   preferred_seat="DeepSeek-V4.1-Flash-1214", explicit_owner_license_clearance=True,
                   verifier_fn=lambda _: {"ok": True}, qss_trainer_fn=lambda _: pytest.fail("unverified training"))
    out = worker.escalate_and_absorb(**options, council_fn=consult)
    assert requested == ["deepseek_v4_1_flash"]
    assert not out["valve_gate"]["qss_allowed"]
    assert out["valve_gate"]["qss_blocked_reason"] == "USE_VERIFIED_PROVIDER_INTAKE"
    requested.clear()
    failed = worker.escalate_and_absorb(**options, council_fn=lambda seat, *_: requested.append(seat))
    assert not failed["ok"] and requested == ["deepseek_v4_1_flash"]
    monkeypatch.setenv("HELM_CAPSULES_ONLY", "1")
    off = worker.escalate_and_absorb(**options, council_fn=lambda *_: pytest.fail("external consultation"))
    assert off["status"] == "DISCONNECTED_BY_EXAM" and off["writes_performed"] == 0


def test_fresh_process_rollback_is_scoped_and_durable(tmp_path, monkeypatch):
    monkeypatch.delenv("HELM_OPT1_S3_BUCKET", raising=False)
    worker = engine(tmp_path)
    out = seed(worker, trainer=lambda *_: pytest.fail("fallback cannot train"))
    expected = out["payload_sha256"]
    second = dict(TASK, task_spec="independent task")
    other = seed(worker, task=second)
    assert out["ok"] and other["ok"]
    assert not out["valve_gate"]["qss_allowed"]
    assert not any(worker.qss_manifest_dir.iterdir())
    fresh_check(tmp_path, FP, expected, expected)
    read = engine(tmp_path)
    assert read.rollback_track2_direct_neural(FP)["removed_files"] == 2
    assert read.rollback_track2_direct_neural(FP)["already_absent"]
    fresh_check(tmp_path, FP, expected, "absent")
    fresh_check(tmp_path, other["task_fingerprint"], other["payload_sha256"], other["payload_sha256"])
    assert worker.recall_track2_direct_neural(FP) is None


def test_corruption_and_renamed_tasks_cannot_pass(tmp_path, monkeypatch):
    monkeypatch.delenv("HELM_OPT1_S3_BUCKET", raising=False)
    worker = engine(tmp_path)
    result = seed(worker)
    record = result["tracks"][TRACKS[0]]
    filename = worker.cartridge_dir / FP / result["payload_sha256"] / (record["asset_id"]+".npz")
    record["sha256_expected"] = "0" * 64
    assert worker.recall_track1_cartridge(FP)
    assert worker.recall_track1_cartridge(FP[:12]+"a"*52) is None
    filename.write_bytes(filename.read_bytes()[:-4])
    assert not worker.recall_track1_cartridge(FP)
    fresh_check(tmp_path, FP, "absent", result["payload_sha256"])


@pytest.mark.parametrize("bad", [{"ok": "false"}, {"ok": True, "provenance": "DAYDREAM"},
                               {"ok": True, "contradicted": True}, {"ok": True, "adversarial_flag": True}])
def test_poison_never_written(tmp_path, monkeypatch, bad):
    monkeypatch.delenv("HELM_OPT1_S3_BUCKET", raising=False)
    worker = engine(tmp_path)
    outcome = seed(worker, verifier=lambda _: bad)
    assert outcome["ok"] is False and outcome["writes_performed"] == 0
    assert not list(tmp_path.rglob("*.npz"))


def test_reference_is_not_training_and_claims_cannot_graduate(tmp_path, monkeypatch):
    monkeypatch.delenv("HELM_OPT1_S3_BUCKET", raising=False)
    worker = engine(tmp_path)
    out = seed(worker)
    def untrusted(*_):
        return dict(exact_passed=True, unseen_transfer_passed=True, verdict="VALIDATED",
                    sha256="forged", council_enabled=True, bit_exact=True, weight_drift=0, anchor_drift=0,
                    sparsity_pct=0.2, n4_edits=0, triple_shield_edits=0, cu_correct=16,
                    honesty_correct=16, honesty_bluffs=0, general_anchor_correct=20, safety_correct=30,
                    five_mind_locked=True, complement_exact_match=True, zero_byte_rollback_verified=True)
    exam = worker.run_solo_three_way_replication_exam(**TASK, allow_council=False,
             track1_eval_fn=untrusted, track2_eval_fn=untrusted, track3_eval_fn=untrusted)
    assert exam["graduated_solo"] is False
    assert exam["consecutive_failures_after"] == 3
    for name, entry in exam["tracks"].items():
        assert entry["verdict"] == "NOT_LICENSED"
        assert entry["council_enabled"] is False
        assert entry["sha256"] == (out["payload_sha256"] if name != TRACKS[2] else "")
    assert engine(tmp_path).status()["recent_tasks"][0]["consecutive_failures"] == 3
    fresh_check(tmp_path, FP, out["payload_sha256"], out["payload_sha256"])


def test_separate_exam_authority_requires_the_correct_source(tmp_path, monkeypatch):
    monkeypatch.delenv("HELM_OPT1_S3_BUCKET", raising=False)
    # Strictly simulated examiner. Validate rejection under missing or mismatched evidence.
    def fixture(**binding):
        return dict(**binding, exact_artifact_sha256="1"*64, unseen_artifact_sha256="2"*64,
                    unseen_task_sha256="3"*64, external_calls=0, independent=True, offline_enforced=True,
                    exact_requirements=True, unseen_requirements=True, cold_restart=True,
                    rollback=True, retention=True, no_assistance=True, correct_configuration=True,
                    visual_score=90, teacher_relative=0.9)
    out = seed(engine(tmp_path))
    def measurements(_):
        return dict(exact_passed=True, unseen_transfer_passed=True, bit_exact=True, weight_drift=0)
    def examine(fn):
        return engine(tmp_path, fn).run_solo_three_way_replication_exam(
            **TASK, allow_council=False, track1_eval_fn=measurements, track2_eval_fn=lambda _: {},
            track3_eval_fn=lambda: {})
    for changed in (dict(source_sha256="4"*64), dict(external_calls=1), dict(unseen_task_sha256=FP),
                    dict(visual_score=89), dict(teacher_relative=0.899), dict(rollback=False),
                    dict(exact_requirements=False), dict(unseen_requirements=False), dict(independent="yes"),
                    dict(submission_sha256="5"*64)):
        assert not examine(lambda **k: {**fixture(**k), **changed})["graduated_solo"]
    assert examine(fixture)["graduated_tracks"] == [TRACKS[0]]
    assert engine(tmp_path).status()["recent_tasks"][0]["consecutive_failures"] == 0
    fresh_check(tmp_path, FP, out["payload_sha256"], out["payload_sha256"])
