"""Checks shared by the three-strike loop. No network access, no authority to train.

Both storage tracks are original FWSP banks. They store different encodings of
the same bytes. Neither changes the language model. Only the examiner owns the
independent result record. A callback supplied with a submission is untrusted.
"""
from __future__ import annotations

import hashlib
import json
import math
import re
from pathlib import Path
from tempfile import TemporaryDirectory

HEX = re.compile("[0-9a-f]{64}")
TRACKS = ("track1_fwsp_cartridge", "track2_fwsp_direct_neural_o4", "track3_qss_bare_brain")
CODECS = ("gf256_mds", "gf257_wht")
TIERS = ("stage11_fwsp_cartridge_v21", "stage11_fwsp_direct_neural_o4")
PREFIXES = ("s11_cart_", "s11_o4_")


def digest(data):
    return hashlib.sha256(data).hexdigest()


def valid_digest(value):
    return isinstance(value, str) and bool(HEX.fullmatch(value))


def within(value, lo, hi):
    return type(value) in (float, int) and lo <= value <= hi and math.isfinite(value)


def count(value, lo, hi):
    return type(value) is int and lo <= value <= hi


def read_bank(api, root: Path, index, fp, record):
    """Require ledger binding, local filenames, exact decoded bytes and full task identity.

    Legacy manifests may contain multiple tasks. Only a payload tied to the
    requested fingerprint by its original ledger entry can be returned.
    """
    if not api or not valid_digest(fp) or record.get("ok") is not True:
        return None
    expected = record.get("sha256_expected")
    aid = record.get("asset_id")
    if not valid_digest(expected) or aid not in (PREFIXES[index]+fp, PREFIXES[index]+fp[:12]):
        return None
    if record.get("sha256_recalled") != expected or record.get("bit_exact") is not True:
        return None
    versioned = aid == PREFIXES[index]+fp
    parent = root / fp / expected if versioned else root
    manifest = parent / (aid + "_manifest.json")
    weights = parent / (aid + ".npz")
    if not manifest.is_file() or not weights.is_file():
        return None
    if any(p.is_symlink() or not p.resolve().is_relative_to(root.resolve()) for p in (parent, manifest, weights)):
        return None
    data = manifest.read_bytes()
    if versioned and (digest(data) != record.get("manifest_sha256")
                      or digest(weights.read_bytes()) != record.get("bank_sha256")):
        return None
    meta = json.loads(data)
    if (meta.get("npz_file") != weights.name or meta.get("codec_mode") != CODECS[index]
            or meta.get("tier") != TIERS[index] or aid not in meta.get("assets", {})):
        return None
    bank = api.FWSPNeuralAssetBank.load_cartridge(manifest)
    raw, receipt = bank.recall_asset_fwsp(aid)
    if (receipt.bit_exact_match is not True or receipt.valve_passed is not True
            or receipt.expected_sha256 != expected or digest(raw) != expected):
        return None
    payload = json.loads(raw)
    if payload.get("task_fingerprint") != fp or payload.get("verifier_receipt", {}).get("ok") is not True:
        return None
    return {"ok": True, "asset_id": aid, "sha256": expected, "recall_ms": receipt.fwsp_recall_ms,
            "payload": payload, "codec": CODECS[index], "source": "reloaded_persistent_fwsp"}


def store_bank(api, root: Path, index, fp, domain, raw):
    """Stage exactly one asset, verify it through the normal read path, then publish."""
    if api is None:
        return {"ok": False, "error": "fwsp_unavailable"}
    if not valid_digest(fp):
        raise ValueError("Invalid task fingerprint")
    expected = digest(raw)
    aid = PREFIXES[index] + fp
    parent = root / fp
    if parent.is_symlink():
        raise ValueError("Invalid task directory")
    parent.mkdir(exist_ok=True)
    dest = parent / expected
    bank = api.FWSPNeuralAssetBank(tier=TIERS[index], codec_mode=CODECS[index])
    asset = bank.compile_asset_fwsp_o4(
        asset_id=aid, title=f"Council reference ({domain})", kind=TIERS[index],
        mime_type="application/json", raw_bytes=raw, pre_codec="none")
    with TemporaryDirectory(dir=root) as tmp:
        staging = Path(tmp) / fp / expected
        files = bank.save_cartridge(staging, aid)
        manifest, weights = Path(files["manifest_path"]), Path(files["npz_path"])
        record = dict(ok=True, track=TRACKS[index], asset_id=aid, codec=CODECS[index], raw_bytes=len(raw),
                      manifest_sha256=digest(manifest.read_bytes()), bank_sha256=digest(weights.read_bytes()),
                      saved_bytes=manifest.stat().st_size + weights.stat().st_size,
                      sha256_expected=expected, sha256_recalled=expected, bit_exact=True,
                      compile_chunks=asset.num_chunks, neural_address=f"neural://fwsp/{CODECS[index]}/{aid}",
                      weight_edits=0, backprop_steps=0, modifies_language_model=False, installed_skill=False)
        checked = read_bank(api, Path(tmp), index, fp, record)
        if not checked:
            raise ValueError("Could not reconstruct the staged FWSP record")
        record["recall_ms"] = checked["recall_ms"]
        staging.rename(dest)
    return record


def evaluate_exam(attestation, *, track, fp, source, result):
    """An external examiner verifies sealed evidence, not the candidate itself.

    An unconfigured examiner may record useful measurements but cannot award
    graduation. Public runtimes must not replace the verifier with a model's
    self-report. Live submissions cannot select or inject this function.
    """
    required = ("exact_passed", "unseen_transfer_passed")
    if any(result.get(k) is not True for k in required):
        return "TASK_EVIDENCE_FAILED_OR_MISSING"
    if not valid_digest(source):
        return "NO_VERIFIED_SOURCE"
    if track != TRACKS[2]:
        drift = "weight_drift" if track == TRACKS[0] else "anchor_drift"
        if result.get("bit_exact") is not True or not within(result.get(drift), 0, 0):
            return "MISSING_OR_NONZERO_DRIFT"
    if attestation is None:
        return "NO_INDEPENDENT_EXAMINER"
    try:
        measurements = digest(json.dumps(result, sort_keys=True, allow_nan=False).encode())
        report = attestation(track=track, task_fingerprint=fp, source_sha256=source,
                             submission_sha256=measurements)
        if (not isinstance(report, dict) or report.get("task_fingerprint") != fp
                or report.get("submission_sha256") != measurements
                or report.get("source_sha256") != source or report.get("track") != track
                or not valid_digest(report.get("exact_artifact_sha256"))
                or not valid_digest(report.get("unseen_artifact_sha256"))
                or not valid_digest(report.get("unseen_task_sha256"))
                or report["unseen_task_sha256"] == fp
                or report["exact_artifact_sha256"] == report["unseen_artifact_sha256"]
                or not count(report.get("external_calls"), 0, 0)):
            return "EXAM_BINDING_FAILED"
        for field in ("independent", "offline_enforced", "exact_requirements", "unseen_requirements",
                      "cold_restart", "rollback", "retention", "no_assistance", "correct_configuration"):
            if report.get(field) is not True:
                return "MISSING_PROOF_" + field.upper()
        if not within(report.get("visual_score"), 90, 100) or not within(
                report.get("teacher_relative"), 0.9, 1e6):
            return "QUALITY_FLOOR_NOT_MET"
        return ""
    except Exception:
        return "EXAMINER_UNAVAILABLE"
