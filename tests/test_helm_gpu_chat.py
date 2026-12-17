"""Live chat regression tests. All worker responses are simulated, with no network access."""
from __future__ import annotations

import secrets

import pytest
from fastapi.testclient import TestClient

import helm_always_on_option1 as option1
from helm_ui import server

STATUS = "/api/fwsp_os/opt1_status"
TALK = "/api/fwsp_os/live_talk"
MESSAGE = {"utterance": "Explain how rain forms.", "defer_tts": True}
HEALTH = {
    "ok": True, "gpu_state": "running", "worker_ready": True, "cap_reached": False,
    "active_instance_id": "private-instance",
    "worker_health": {"ok": True, "ready": True, "reachable": True, "loading": False, "debug": "private-diagnostics"},
}


@pytest.fixture
def chat(monkeypatch, tmp_path):
    monkeypatch.setenv("HELM_PUBLIC_MODE", "1")
    monkeypatch.setenv("HELM_PUBLIC_GPU_TALK_ENABLED", "1")
    monkeypatch.delenv("HELM_UNFETTERED_ACCESS", raising=False)
    monkeypatch.setenv("HELM_OPT1_GPU_GATEWAY_URL", "https://worker.invalid")
    monkeypatch.setenv("HELM_OPT1_GPU_GATEWAY_TOKEN", secrets.token_hex(16))
    monkeypatch.setattr(option1, "LWS", None)
    monkeypatch.setattr(option1, "SELF_INV", None)
    orch = option1.Option1AlwaysOnOrchestrator(tmp_path, spend_state_path=tmp_path / "ledger.json")
    monkeypatch.setattr(option1, "Option1AlwaysOnOrchestrator", lambda root: orch)
    responses = {"status": HEALTH, "talk": {"ok": True, "reply_text": "Water vapor condenses into droplets."}}
    calls = []

    def post(url, token, payload, **kwargs):
        path = url.rsplit("/", 1)[-1]
        calls.append((path, payload, kwargs))
        response = responses[path]
        if isinstance(response, Exception):
            raise response
        return response

    monkeypatch.setattr(orch, "_post_json", post)
    with TestClient(server.create_app()) as client:
        yield client, orch, responses, calls


def test_status_checks_worker_once_without_wake_spend_or_verified_chat(chat):
    client, orch, _, calls = chat
    response = client.get(STATUS)
    status = response.json()
    assert status["worker_ready"] is True and status["chat_ready"] is True
    assert status["chat_verified"] is False
    assert "private-" not in response.text and "worker_health" not in status
    assert client.get(STATUS).json()["gpu_state"] == "ready"
    assert [path for path, _, _ in calls] == ["status"]
    assert calls[0][2]["timeout"] <= 5
    assert orch.spend_guard.status()["spent_usd"] == 0


def test_status_obeys_permissions_and_missing_credentials(chat, monkeypatch):
    client, orch, _, calls = chat
    monkeypatch.delenv("HELM_PUBLIC_GPU_TALK_ENABLED")
    assert client.get(STATUS).json()["gpu_state"] == "disabled"
    sandbox = client.post(TALK, json={"utterance": "What is FWSP?", "defer_tts": True}).json()
    assert sandbox["chat_verified"] is False and sandbox["chat_ready"] is False
    monkeypatch.setenv("HELM_UNFETTERED_ACCESS", "1")
    monkeypatch.delenv("HELM_OPT1_GPU_GATEWAY_TOKEN")
    assert client.get(STATUS).json()["chat_ready"] is False
    assert client.post(TALK, json=MESSAGE).status_code == 503
    assert not calls and orch.spend_guard.status()["spent_usd"] == 0


@pytest.mark.parametrize("result, expected", [
    ({"ok": True, "gpu_state": "running", "worker_ready": True}, "unavailable"),
    ({**HEALTH, "worker_health": {"ready": False, "loading": True}}, "warming"),
    ({**HEALTH, "worker_health": {"ready": True, "reachable": False}}, "unavailable"),
    ({**HEALTH, "worker_health": {"ready": True, "error": "private-details"}}, "unavailable"),
    ({**HEALTH, "cap_reached": True}, "spend_cap_reached"),
    ({"ok": True, "gpu_state": "stopped"}, "offline"),
    (TimeoutError(), "unavailable"),
])
def test_worker_configuration_is_not_readiness(chat, result, expected):
    client, _, responses, _ = chat
    responses["status"] = result
    data = client.get(STATUS).json()
    assert data["gpu_state"] == expected
    assert not data["chat_ready"] and not data["chat_verified"]


@pytest.mark.parametrize("failure, code", [
    ({"ok": False, "error": "private-data"}, 502),
    ({}, 502),
    ({"ok": True, "reply_text": "    "}, 502),
    ({"ok": True, "reply_text": ["private-data"]}, 502),
    ({"ok": True, "reply_text": "private-data", "fallback": True}, 502),
    ({"ok": False, "http_status": 402}, 429),
    ({"ok": False, "http_status": 503}, 503),
    (TimeoutError(), 504),
])
def test_failed_turn_never_falls_through_to_a_fake_answer_or_success(chat, failure, code):
    client, _, responses, calls = chat
    responses["talk"] = failure
    failure_response = client.post(TALK, json=MESSAGE)
    body = failure_response.json()
    assert failure_response.status_code == code and not body["ok"] and not body["chat_verified"]
    assert body["error"] and not body["reply_text"] and not body.get("audio_b64")
    assert "private-data" not in failure_response.text
    assert "restart" not in failure_response.text.lower()
    # A green health endpoint cannot turn a failed chat into a verified one.
    status = client.get(STATUS).json()
    assert status["worker_ready"] is True and not status["chat_verified"] and not status["chat_ready"]
    assert [path for path, _, _ in calls].count("talk") == 1


def test_ambiguous_gateway_waking_checks_live_details_and_never_replays(chat):
    client, _, responses, calls = chat
    assert client.get(STATUS).json()["worker_ready"] is True
    responses["talk"] = {"ok": True, "waking": True, "gpu_state": "warming_model"}
    error = client.post(TALK, json=MESSAGE)
    assert error.status_code == 502 and error.json()["gpu_state"] == "chat_failed"
    assert [path for path, _, _ in calls] == ["status", "talk", "status"]
    responses["status"] = {**HEALTH, "worker_ready": False, "worker_health": {"loading": True, "ready": False}}
    loading = client.post(TALK, json=MESSAGE)
    assert loading.status_code == 503 and loading.json()["gpu_state"] == "warming"
    assert loading.headers["retry-after"] == "5"
    assert [path for path, _, _ in calls].count("talk") == 2


def test_real_turn_after_error_recovers_and_preserves_worker_metadata(chat):
    client, _, responses, calls = chat
    responses["talk"] = {"ok": False}
    assert client.post(TALK, json=MESSAGE).status_code == 502
    assert client.get(STATUS).json()["gpu_state"] == "chat_failed"
    responses["talk"] = {
        "ok": True, "reply_text": "Rain forms when droplets become heavy enough to fall.",
        "active_grade": 1, "active_model_id": "Qwen/Qwen3-8B", "brain_backend": "senior_council:test",
        "gen_ms": 48001.5, "billed_seconds": 10.0,
    }
    result = client.post(TALK, json=MESSAGE).json()
    assert result["ok"] and result["chat_verified"] and result["chat_ready"]
    for field in ("reply_text", "active_grade", "active_model_id", "gen_ms", "brain_backend"):
        assert result[field] == responses["talk"][field]
    assert calls[-1][1]["speaker"] == "visitor"
    assert 0 < calls[-1][2]["timeout"] <= 45.0
    assert calls[-1][2]["max_bytes"] == 6_291_456
    assert client.get(STATUS).json()["chat_verified"] is True


def test_spend_cap_prevents_inference_and_health_dispatch(chat):
    client, orch, _, calls = chat
    orch.spend_guard.monthly_cap_usd = 0
    assert client.get(STATUS).json()["gpu_state"] == "spend_cap_reached"
    response = client.post(TALK, json=MESSAGE)
    assert response.status_code == 429 and response.json()["ok"] is False
    assert not calls
