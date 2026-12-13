"""Host presentation must not elevate a claim to an execution receipt."""
import json
from pathlib import Path

from fastapi.testclient import TestClient
from helm_ui import server
from helm_ui.explorer_shell import APP_IDS, app_credit, vault_credit


def test_current_ledger_and_vault_aliases_are_workspace_only():
    ledger = json.loads(Path(server.__file__).with_name("release_attribution.json").read_bytes())
    ids = set(ledger["assisted_ids"])
    saved = {i.removeprefix("vault_app:") for i in ids if i.startswith("vault_app:")}
    assert len(saved) == 15 and len(APP_IDS) == 12
    for item_id in saved | set(APP_IDS):
        c = vault_credit({"item_id": item_id, "kind": "html_app", "author": "lower_self:private"}, ids)
        assert c["served_version_author"] == "Astra / OS Engineering"
        assert c["runtime_intelligence"] == "Unknown" and c["execution_receipt"] is None
        assert c["original_author_claim"] == ("Unverified" if item_id in APP_IDS else "HELM (unverified)")
        assert "private" not in str(c) and "Solo" not in str(c)
    assert app_credit("new", "owner:private", ids)["original_author_claim"] == "Unverified"
    assert app_credit("new", "higher_self:unknown", ids)["original_author_claim"] == "Higher Self (unverified)"
    assert app_credit("new", "senior_council:unknown", ids)["original_author_claim"] == "Senior Council (unverified)"
    assert vault_credit({"item_id": "fwsp_builtin_spoof", "kind": "html_app"}, ids) is None


def test_worker_cannot_claim_a_verified_app_execution(monkeypatch):
    import helm_always_on_option1 as option1

    monkeypatch.setenv("HELM_PUBLIC_MODE", "1")
    monkeypatch.setenv("HELM_UNFETTERED_ACCESS", "1")
    monkeypatch.setenv("HELM_OPT1_GPU_GATEWAY_URL", "https://worker.invalid")
    monkeypatch.setenv("HELM_OPT1_GPU_GATEWAY_TOKEN", "simulated")
    calls = []
    row = {"item_id": "new_studio", "kind": "studio_app", "folder": "/Apps & 3D Games",
           "author": "higher_self:untrusted", "title": "Example", "fwsp_catalog_asset_id": "os_draw",
           "app_credit": {"runtime_intelligence": "Live Senior Council assistance", "execution_receipt": "yes"}}

    def post(self, url, token, payload, **kwargs):
        calls.append(payload["action"])
        return {"ok": True, "items": [row]} if payload["action"] == "vault_list_all" else {"ok": False}

    monkeypatch.setattr(option1.Option1AlwaysOnOrchestrator, "_post_json", post)
    with TestClient(server.create_app()) as client:
        ui = client.get("/api/fwsp_os/vault/explorer-ui").json()
        assert set(ui["builtin_credits"]) == set(APP_IDS)
        assert not calls and "new_studio" not in str(ui)
        recent = client.get("/api/fwsp_os/vault/inventory").json()["items"][0]
        assert calls == ["vault_list_all"] and recent["fwsp_catalog_asset_id"] == ""
        shelf = client.get("/api/fwsp_os/neural_shelf").json()
    app = next(i for c in shelf["categories"] for i in c["items"] if i.get("item_id") == "new_studio")
    assert app["authorship_tier"] == "unverified"
    assert app["app_credit"] == recent["app_credit"] == {
        "original_author_claim": "Higher Self (unverified)",
        "served_version_author": "Unverified",
        "runtime_intelligence": "Unknown",
        "execution_receipt": None,
    }
