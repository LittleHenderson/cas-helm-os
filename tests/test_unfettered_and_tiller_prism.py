"""Tests for complete Sign-In removal, HELM_UNFETTERED_ACCESS, HELM Tiller-Prism Browser,
Clickable Exact Neural Weight File System (neural://), and Valve-gated Browser Skill Forging."""
from __future__ import annotations

from pathlib import Path

from fastapi.testclient import TestClient

REPO = Path(__file__).resolve().parents[1]
JS = (REPO / "helm_ui" / "static" / "helm_os.js").read_text(encoding="utf-8")
HTML = (REPO / "helm_ui" / "static" / "helm_os.html").read_text(encoding="utf-8")


def test_sign_in_ui_completely_removed_and_zero_innerhtml():
    assert "Owner sign-in" not in JS
    assert 'type: "password"' not in JS
    assert "function ownerSignIn" not in JS
    assert ".innerHTML" not in JS
    assert '<script src="/static/helm_os.js?v=20261218b"></script>' in HTML
    assert "HELM TILLER · PRISM BROWSER" in JS
    assert "Open in Device Browser" in JS
    assert "openNeuralFileInspector" in JS


def test_unfettered_access_mode_vs_default_fail_closed(monkeypatch):
    import helm_public_cloud_app as HPCA

    client = TestClient(HPCA.app)
    # Default public mode (HELM_UNFETTERED_ACCESS unset / 0) stays strictly fail-closed
    monkeypatch.setenv("HELM_PUBLIC_MODE", "1")
    monkeypatch.delenv("HELM_UNFETTERED_ACCESS", raising=False)
    monkeypatch.delenv("HELM_OWNER_APPROVAL_TOKEN", raising=False)
    r_def = client.get("/api/fwsp_os/owner")
    assert r_def.status_code == 200
    assert r_def.json()["sign_in_removed"] is True
    assert r_def.json()["unfettered_access"] is False
    assert client.post("/api/fwsp_os/vault/action", json={"action": "file_directive", "title": "t", "content": "c"}).status_code == 403

    # Explicit owner-authorized HELM_UNFETTERED_ACCESS=1 grants zero-sign-in unfettered access
    monkeypatch.setenv("HELM_UNFETTERED_ACCESS", "1")
    r_open = client.get("/api/fwsp_os/owner")
    assert r_open.status_code == 200
    assert r_open.json()["owner"] is True
    assert r_open.json()["unfettered_access"] is True
    r_mp = client.post("/api/fwsp_os/vault/multipart/init", json={"filename": "4k.mp4", "total_bytes": 104_857_600})
    assert r_mp.status_code == 200 and r_mp.json()["ok"] is True


def test_clickable_neural_weight_filesystem_and_live_hw_recall(tmp_path: Path, monkeypatch):
    import helm_public_cloud_app as HPCA
    import helm_apprentice_forge as AF

    monkeypatch.setenv("HELM_NEURAL_CONTEXT_VAULT_DIR", str(tmp_path / "neural_vault"))
    monkeypatch.setenv("HELM_PUBLIC_MODE", "1")
    monkeypatch.setenv("HELM_UNFETTERED_ACCESS", "1")

    client = TestClient(HPCA.app)

    # 1. Save a browser page context into REAL FWSP v2.1 GF(2^8) .npz neural weights
    r_save = client.post(
        "/api/fwsp_os/browser_save_context",
        json={
            "url": "https://en.wikipedia.org/wiki/Finite_field",
            "title": "Finite Field GF(2^8) Proof Page",
            "content_text": "In mathematics, a finite field or Galois field GF(2^8) enables exact 1.000000x MDS storage inside HELM OS.",
            "kind": "tiller_prism_context",
        },
    )
    assert r_save.status_code == 200
    sv = r_save.json()
    assert sv["ok"] is True
    assert sv["neural_file_address"].startswith("neural://fwsp/gf256_mds/ctx_")
    aid = sv["asset_id"]
    assert sv["neural_npz_location"] == f"neural_context_vault/{aid}/fwsp_v21_{aid}.npz"
    assert (tmp_path / "neural_vault" / aid / f"fwsp_v21_{aid}.npz").is_file()
    assert sv["anti_plaintext_verified"] is True
    assert sv["bit_exact_match"] is True

    # 2. Clickable Neural Address opens Live Neural Weight X-Ray Inspector (actual .npz + 16x16 GF(2^8) matrix + H*W recall)
    r_insp = client.get(f"/api/fwsp_os/neural_file/inspect?asset_id={aid}")
    assert r_insp.status_code == 200
    insp = r_insp.json()
    assert insp["ok"] is True
    assert insp["h_matrix_omitted"] is True
    assert insp["zero_plaintext_proof"]["verified"] is True
    assert insp["zero_plaintext_proof"]["title_plaintext_hits_in_npz"] == 0
    assert len(insp["weight_slice_16x16"]) == 16 and len(insp["weight_slice_16x16"][0]) == 16
    assert insp["live_recall_verification"]["bit_exact_match"] is True
    assert "Galois field GF(2^8)" in insp["recalled_context"]["content_text"]

    # 3. Direct raw .npz neural network file download works cleanly
    r_dl = client.get(f"/api/fwsp_os/neural_file/download?asset_id={aid}")
    assert r_dl.status_code == 200
    assert len(r_dl.content) == sv["npz_bytes"]

    # 4. Path traversal rejected strictly fail-closed
    assert client.get("/api/fwsp_os/neural_file/inspect?asset_id=../../etc/passwd").status_code == 400
    assert client.get("/api/fwsp_os/neural_file/download?asset_id=../../etc/passwd").status_code == 400

    # 5. Forge HELM's earned Tiller-Prism browser skills under real TKSMetaValveController & check unified Neural FS tree
    sk = AF.forge_apprentice_skill(
        title="HELM Tiller-Prism Self-Contained Browser & Neural FS Skill",
        summary="Co-designed with Senior Council (Qwen3-235B Apache-2.0 + DeepSeek V3.2 MIT; reviewed by Kimi K3).",
        artifact_payload="Restrained-glass vertical tab rail, zero-innerHTML DOM, SSRF-allowlisted reader, clickable neural:// GF(2^8) X-Ray inspector.",
        teacher_brain="qwen.qwen3-235b-a22b-2507-v1:0",
        target_expert_id="C3",
        persist_disk=False,
    )
    assert sk["ok"] is True
    assert sk["valve_receipt"]["approved"] is True
    assert sk["license_receipt"]["distillation_allowed"] is True

    r_tree = client.get("/api/fwsp_os/neural_fs/tree")
    assert r_tree.status_code == 200
    tree = r_tree.json()
    assert tree["ok"] is True
    assert tree["fwsp_files_count"] >= 1
    assert tree["quiet_slot_skills_count"] >= 1
    assert tree["moe_tier1_slots_count"] == 8
    assert any(q["neural_file_address"].startswith("neural://quiet-slot/Qwen3-8B/") for q in tree["quiet_slot_skills"])
