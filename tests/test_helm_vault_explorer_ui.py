"""Host Explorer launch mapping and separation from worker-provided code."""
from fastapi.testclient import TestClient

from helm_ui import server
from helm_ui.explorer_shell import APP_IDS, MEDIA_IDS


def test_explorer_template_is_static_and_only_receives_data(monkeypatch):
    monkeypatch.setenv("HELM_PUBLIC_MODE", "1")
    with TestClient(server.create_app()) as client:
        response = client.get("/api/fwsp_os/vault/explorer-ui")
    assert response.status_code == 200
    ui = response.json()
    assert ui["apps"]["fwsp_builtin_app_os_music"] == "os_music"
    assert ui["apps"]["fwsp_builtin_app_os_calculator"] == "os_calculator"
    assert ui["apps"]["fwsp_builtin_app_orbital_noetic"] == "helm4b_scifi_station_fps_playable"
    assert APP_IDS.keys().isdisjoint(MEDIA_IDS)
    builtins = {item["item_id"]: item for item in ui["builtins"]}
    assert builtins.keys() == APP_IDS.keys() | MEDIA_IDS.keys()
    assert builtins["fwsp_builtin_app_os_music"]["folder"] == "/Apps & 3D Games"
    assert all(set(item) == {"item_id", "title", "folder", "kind", "mime_type"} for item in ui["builtins"])
    template = ui["template"]
    assert template.count("__HELM_EXPLORER_CAP__") == template.count("__HELM_SNAP_JSON__") == 1
    assert "helm-explorer-launch" in template and "helm-explorer-error" in template
    for forbidden in ("helm-vault-action", "spinup_url", ".innerHTML", "fetch(", "eval("):
        assert forbidden not in template


def test_explorer_inventory_uses_ids_not_titles_or_worker_targets(monkeypatch):
    import helm_always_on_option1 as option1

    monkeypatch.setenv("HELM_PUBLIC_MODE", "1")
    monkeypatch.setenv("HELM_UNFETTERED_ACCESS", "1")
    monkeypatch.setenv("HELM_OPT1_GPU_GATEWAY_URL", "https://worker.invalid")
    monkeypatch.setenv("HELM_OPT1_GPU_GATEWAY_TOKEN", "simulated")

    def post(self, url, token, payload, **kwargs):
        assert payload["action"] == "vault_list_all"
        return {"ok": True, "items": [
            {"item_id": item_id, "title": "Same title", "fwsp_catalog_asset_id": "os_draw"}
            for item_id in ("fwsp_builtin_app_os_music", "fwsp_builtin_app_os_calculator", "fwsp_builtin_app_unknown")
        ]}

    monkeypatch.setattr(option1.Option1AlwaysOnOrchestrator, "_post_json", post)
    with TestClient(server.create_app()) as client:
        rows = client.get("/api/fwsp_os/vault/inventory").json()["items"]
    assert [row["fwsp_catalog_asset_id"] for row in rows] == ["os_music", "os_calculator", ""]
