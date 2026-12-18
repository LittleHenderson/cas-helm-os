"""Endpoint regressions with a simulated worker. No model, network or persistent writes."""
from __future__ import annotations

import asyncio
import base64
import secrets
import threading
from concurrent.futures import ThreadPoolExecutor

import pytest
from fastapi.testclient import TestClient

import helm_always_on_option1 as option1
from helm_ui import server


@pytest.fixture
def worker(monkeypatch):
    monkeypatch.setenv("HELM_PUBLIC_MODE", "1")
    monkeypatch.setenv("HELM_UNFETTERED_ACCESS", "1")
    monkeypatch.setenv("HELM_OPT1_GPU_GATEWAY_URL", "https://gateway.invalid")
    monkeypatch.setenv("HELM_OPT1_GPU_GATEWAY_TOKEN", secrets.token_hex(16))
    responses = {}
    calls = []

    def post(self, url, token, payload, **kwargs):
        calls.append(payload)
        response = responses.get(payload["action"], {"ok": False, "http_status": 504})
        return response(payload) if callable(response) else dict(response)

    monkeypatch.setattr(option1.Option1AlwaysOnOrchestrator, "_post_json", post)
    with TestClient(server.create_app()) as client:
        yield client, responses, calls


def test_chat_job_validate_and_poll(worker, monkeypatch):
    client, responses, calls = worker
    endpoint = "/api/fwsp_os/vault/action"
    start = {"action": "start_chat_job", "utterance": "Build a timer"}
    poll = {"action": "poll_chat_job", "job_id": "job_example"}
    assert client.post(endpoint, json={**start, "utterance": " "}).status_code == 400
    assert client.post(endpoint, json={**poll, "job_id": "job/example"}).status_code == 400
    assert not calls
    responses["start_chat_job"] = {"ok": True, "status": "running", "job_id": "job_example"}
    assert client.post(endpoint, json=start).json()["job_id"] == "job_example"
    assert calls[-1]["mode"] == "build_live_app"
    assert client.post(endpoint, json=poll).status_code == 502
    responses["poll_chat_job"] = {"ok": False, "status": "not_found", "reason": "Job expired or unknown."}
    assert client.post(endpoint, json=poll).json()["status"] == "not_found"
    responses["poll_chat_job"] = {"ok": True, "status": "done", "result": {"ok": True, "reply_text": "Ready"}}
    assert client.post(endpoint, json=poll).json()["result"]["reply_text"] == "Ready"
    monkeypatch.delenv("HELM_OPT1_GPU_GATEWAY_TOKEN")
    monkeypatch.delenv("HELM_OPT1_GPU_GATEWAY_URL")
    assert client.post(endpoint, json=start).status_code == 503
    assert [call["action"] for call in calls].count("start_chat_job") == 1


def test_unreachable_vault_does_not_claim_a_save_or_an_empty_inventory(worker):
    client, _, _ = worker
    for path, payload in (
        ("action", {"action": "file_directive", "content": "Example"}),
        ("multipart/init", {"filename": "sample.mp4", "total_bytes": 9_000_000}),
    ):
        response = client.post("/api/fwsp_os/vault/" + path, json=payload)
        assert response.status_code == 502 and response.json()["ok"] is False
    response = client.get("/api/fwsp_os/vault/inventory")
    assert response.status_code == 502 and "items" not in response.json()


def test_private_inventory_and_shelf_preserve_owner_boundary(worker, monkeypatch):
    client, _, calls = worker
    monkeypatch.delenv("HELM_UNFETTERED_ACCESS")
    assert client.get("/api/fwsp_os/vault/inventory").status_code == 403
    assert client.get("/api/fwsp_os/neural_shelf").status_code == 200
    assert not calls


def test_shelf_merges_app_metadata_and_media_with_partial_sources(worker, monkeypatch):
    import helm_voicestudio_masters_fwsp as masters

    monkeypatch.setattr(masters, "load_voicestudio_masters_catalog", lambda _: masters.MASTER_SPECS)
    client, responses, calls = worker
    app = {"item_id": "app_timer", "folder": "/Apps & 3D Games", "title": "Timer"}
    entries = [
        {"item_id": "photo_one", "folder": "/Pictures & Photos", "title": "Lake"},
        {"item_id": "song_one", "folder": "/Music & Audio", "title": "Piano"},
        {"item_id": "movie_one", "folder": "/Movies & Videos", "title": "Walk"},
        {"item_id": "book_one", "folder": "/Documents", "title": "Notes.pdf", "byte_size": 80},
        {"item_id": "zip_one", "folder": "/Whole Files & Archives", "title": "Archive.zip", "byte_size": 90},
        app,
    ]
    responses["vault_list_all"] = {"ok": True, "items": entries}
    responses["lantern_list_targets"] = {"ok": True, "targets": [{**app, "author": "lower_self:example"}]}
    body = client.get("/api/fwsp_os/neural_shelf").json()
    rows = [row for category in body["categories"] for row in category["items"]]
    assert len(rows) == body["total_items"]
    voices = {row["clip_id"]: row for row in rows if row.get("clip_id")}
    assert voices["orig_quay2_master"]["voice_key"] == "quay2_master"
    assert voices["orig_quay_master"]["voice_key"] == "quay_master"
    assert voices["orig_wakil_master"]["voice_key"] == "wakil_master"
    assert "SNAC" in voices["r159_snac_roundtrip_wakil"]["title"]
    previews = [row for row in rows if row.get("kind") == "cloud_vm"]
    assert len(previews) == 3 and all(row["status"] == "PREVIEW" for row in previews)
    assert sum(row.get("item_id") == "app_timer" for row in rows) == 1
    indexed = {row["item_id"]: row for row in rows if row.get("item_id")}
    assert indexed["app_timer"]["authorship_tier"] == "unverified"
    assert indexed["app_timer"]["external_code_edits"] is None
    assert body["provenance_counts"]["solo_helm"] == 0
    assert not any(row.get("authorship_tier") == "solo_helm" for row in rows)
    assert all(row["authorship_label"] == "Astra Engineering" for row in rows
               if row["id"] == "cart:living_vault_explorer")
    assert [indexed[x]["kind"] for x in ("photo_one", "song_one", "movie_one")] == ["picture", "music", "movie"]
    for key in ("book_one", "zip_one"):
        assert indexed[key]["launch_type"] == "vault_file"
        assert indexed[key]["stream_url"] == "/api/fwsp_os/vault/media/" + key
    assert {"apprentice", "specialists"}.issubset(body["unavailable_sources"])
    responses["vault_list_all"] = {"ok": True, "items": []}
    assert client.get("/api/fwsp_os/vault/inventory").json()["count"] == 0
    assert sum(call["action"] == "vault_list_all" for call in calls) == 2


def test_simultaneous_status_reads_share_one_request(worker, monkeypatch):
    client, responses, calls = worker
    joined = threading.Event()

    class ObservedRead(server.Future):
        def result(self, timeout=None):
            joined.set()
            return super().result(timeout=timeout)

    def status(payload):
        if not joined.wait(timeout=5):
            return {"ok": False}
        return {"ok": True, "status": {"registered_capabilities": 13}}

    monkeypatch.setattr(server, "Future", ObservedRead)
    responses["orchestrator_status"] = status
    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(client.get, ["/api/fwsp_os/orchestrator/status"] * 2))
    assert all(response.json()["source"] == "live_gpu" for response in results)
    assert calls == [{"action": "orchestrator_status"}]


def test_advertised_voices_pass_the_public_filter(worker, monkeypatch):
    client, _, _ = worker

    def identify_voice(self, *, voice, **kwargs):
        return {"ok": True, "voice": option1.sanitize_public_voice(voice)}

    monkeypatch.setattr(option1.Option1AlwaysOnOrchestrator, "talk_turn", identify_voice)
    monkeypatch.setattr(option1.Option1AlwaysOnOrchestrator, "speak_text", identify_voice)
    for route in ("live_talk", "speak"):
        for alias, name, _ in option1.VOICE_ROSTER:
            response = client.post("/api/fwsp_os/" + route, json={"text": "Hello", "voice": alias})
            assert option1.VOICE_ALIAS_MAP[response.json()["voice"]][0] == name
    assert option1.sanitize_public_voice("unknown") == "george"


def test_timed_out_speech_keeps_capacity_until_worker_finishes(worker, monkeypatch):
    client, _, _ = worker
    release = threading.Event()
    original_wait = asyncio.wait_for

    def speak(self, **kwargs):
        release.wait(5)
        return {"ok": True}

    async def deadline(awaitable, timeout):
        if timeout == 35.0:
            raise asyncio.TimeoutError
        return await original_wait(awaitable, timeout)

    monkeypatch.setattr(option1.Option1AlwaysOnOrchestrator, "speak_text", speak)
    monkeypatch.setattr(asyncio, "wait_for", deadline)
    try:
        statuses = [client.post("/api/fwsp_os/speak", json={"text": "Hello"}).status_code for _ in range(3)]
        assert statuses == [504, 504, 429]
    finally:
        release.set()


def test_vault_stream_whole_file_seek_suffix_and_invalid_ranges(worker, monkeypatch):
    client, responses, _ = worker
    credential = secrets.token_hex(32)
    monkeypatch.setenv("HELM_OWNER_APPROVAL_TOKEN", credential)
    client.headers["X-HELM-Owner-Token"] = credential
    data = b"abcdefghijklmnop"

    def read_window(payload):
        start, end = payload["start"], payload.get("end")
        if start >= len(data):
            return {"ok": False, "http_status": 416 if start == len(data) else 503}
        # A four-byte stand-in for the live worker's two-MiB maximum.
        end = min(len(data) - 1, start + 3, len(data) - 1 if end is None else end)
        return {
            "ok": True, "start": start, "end": end, "total_bytes": len(data),
            "data_b64": base64.b64encode(data[start:end + 1]).decode("ascii"),
            "mime_type": "video/mp4", "item_id": payload["item_id"],
        }

    responses["vault_stream_s3_range"] = read_window
    endpoint = "/api/fwsp_os/vault/media/vault_s3_video"
    full = client.get(endpoint)
    assert full.status_code == 200 and full.content == data
    assert "content-range" not in full.headers
    for spec, start, end in (("0-0", 0, 0), ("2-12", 2, 12), ("8-", 8, 15), ("-5", 11, 15), ("12-40", 12, 15)):
        result = client.get(endpoint, headers={"Range": "bytes=" + spec})
        assert result.status_code == 206
        assert result.headers["content-range"] == f"bytes {start}-{end}/16"
        assert int(result.headers["content-length"]) == end - start + 1
        assert result.content == data[start:end + 1]
    for spec in ("16-", "17-", "-0", "8-5", "invalid"):
        result = client.get(endpoint, headers={"Range": "bytes=" + spec})
        assert result.status_code == 416
        assert result.headers["content-range"] == "bytes */16"
    responses["vault_stream_s3_range"] = {"ok": False, "http_status": 503, "error": "offline"}
    assert client.get(endpoint, headers={"Range": "bytes=2-3"}).status_code == 502


def test_public_demo_media_grant_only_covers_named_test_data(worker, monkeypatch):
    client, _, calls = worker
    def checked(self, url, token, payload, **kwargs):
        calls.append(payload)
        assert kwargs["owner_authorized"] is True
        return {"ok": True, "start": 0, "end": 2, "total_bytes": 3, "item_id": payload["item_id"],
                "mime_type": "video/mp4", "data_b64": base64.b64encode(b"ABC").decode("ascii")}
    monkeypatch.setattr(option1.Option1AlwaysOnOrchestrator, "_post_json", checked)
    demo = "/api/fwsp_os/vault/media/vault_s3_movies_videos_helm_nebula_8k_proof_mp4_1155c7f2"
    for route in (demo + "_copy", "/api/fwsp_os/vault/media/vault_private_photo"):
        assert client.get(route).status_code == 403
    assert calls == []
    assert client.get(demo, headers={"Range": "bytes=0-2"}).content == b"ABC"
    monkeypatch.setenv("HELM_UNFETTERED_ACCESS", "0")
    assert client.get(demo).status_code == 403
    assert len(calls) == 1
    credential = secrets.token_hex(32)
    monkeypatch.setenv("HELM_OWNER_APPROVAL_TOKEN", credential)
    assert client.get(demo + "_copy", headers={"X-HELM-Owner-Token": credential}).content == b"ABC"
    assert len(calls) == 2
