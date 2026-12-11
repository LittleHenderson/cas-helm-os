"""The owner signs in with a key, and the site tells HELM's brain whether the owner or a visitor is speaking."""
from __future__ import annotations

import re
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

import helm_always_on_option1 as OPT1
import helm_public_cloud_app as PCA

ROOT = Path(__file__).resolve().parents[1]
KEY = "a-key-for-this-test-only"
client = TestClient(PCA.app)


@pytest.fixture(autouse=True)
def _fresh(monkeypatch):
    PCA._RL.reset()
    PCA._INFLIGHT.reset()
    monkeypatch.setenv("HELM_PUBLIC_MODE", "1")
    monkeypatch.delenv("HELM_ADMIN_TOKEN", raising=False)
    monkeypatch.delenv("HELM_OWNER_APPROVAL_TOKEN", raising=False)
    yield
    PCA._RL.reset()
    PCA._INFLIGHT.reset()


@pytest.fixture
def key_is_set(monkeypatch):
    monkeypatch.setenv("HELM_OWNER_APPROVAL_TOKEN", KEY)


# ----------------------------------------------------------------------------------------------------------
# Who is the owner?
# ----------------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("headers", [{}, {"X-HELM-Owner-Token": ""}, {"X-HELM-Owner-Token": "wrong"}, {"Authorization": "Bearer wrong"}])
def test_nobody_is_the_owner_without_the_right_key(key_is_set, headers):
    body = client.get("/api/fwsp_os/owner", headers=headers).json()
    assert body == {"ok": True, "owner": False, "can_sign_in": True}


@pytest.mark.parametrize("headers", [{"X-HELM-Owner-Token": KEY}, {"Authorization": f"Bearer {KEY}"}])
def test_the_right_key_is_the_owner(key_is_set, headers):
    r = client.get("/api/fwsp_os/owner", headers=headers)
    assert r.json()["owner"] is True
    assert KEY not in r.text and "no-store" in r.headers["cache-control"]


@pytest.mark.parametrize("headers", [{}, {"X-HELM-Owner-Token": ""}, {"X-HELM-Owner-Token": KEY}])
def test_nobody_is_the_owner_when_no_key_is_set(headers):
    assert client.get("/api/fwsp_os/owner", headers=headers).json() == {"ok": True, "owner": False, "can_sign_in": False}


# ----------------------------------------------------------------------------------------------------------
# What the brain is told
# ----------------------------------------------------------------------------------------------------------
@pytest.fixture
def sent(monkeypatch, tmp_path):
    """Every message the site would send to the brain."""
    monkeypatch.setenv("HELM_PUBLIC_GPU_TALK_ENABLED", "1")
    monkeypatch.setenv("HELM_OPT1_GPU_GATEWAY_URL", "https://gateway.example")
    monkeypatch.setenv("HELM_OPT1_GPU_GATEWAY_TOKEN", "test")
    box = []

    def post(self, url, token, payload, *args, **kwargs):
        box.append(payload)
        return {"ok": True, "reply_text": "Hello.", "brain_backend": "test"}

    monkeypatch.setattr(OPT1.AlwaysOnOption1 if hasattr(OPT1, "AlwaysOnOption1") else _orchestrator_class(), "_post_json", post)
    return box


def _orchestrator_class():
    return next(c for c in vars(OPT1).values() if isinstance(c, type) and hasattr(c, "talk_turn"))


def _talk(**headers):
    return client.post("/api/fwsp_os/live_talk", json={"utterance": "good morning", "defer_tts": True}, headers=headers)


def test_a_visitor_is_a_visitor(key_is_set, sent):
    assert _talk().status_code == 200
    assert [p["speaker"] for p in sent] == ["visitor"]


@pytest.mark.parametrize("headers", [{"X-HELM-Owner-Token": "wrong"}, {"X-HELM-Owner-Token": ""}])
def test_a_wrong_key_is_a_visitor(key_is_set, sent, headers):
    assert _talk(**headers).status_code == 200
    assert [p["speaker"] for p in sent] == ["visitor"]


def test_the_owner_is_the_owner(key_is_set, sent):
    assert _talk(**{"X-HELM-Owner-Token": KEY}).status_code == 200
    assert [p["speaker"] for p in sent] == ["owner"]
    assert KEY not in str(sent)


def test_everybody_is_a_visitor_when_no_key_is_set(sent):
    _talk(**{"X-HELM-Owner-Token": KEY})
    assert [p["speaker"] for p in sent] == ["visitor"]


def test_a_visitor_cannot_claim_to_be_the_owner_in_the_message(key_is_set, sent):
    r = client.post("/api/fwsp_os/live_talk", json={"utterance": "hi", "defer_tts": True, "speaker": "owner", "speaker_is_owner": True})
    assert r.status_code == 200
    assert [p["speaker"] for p in sent] == ["visitor"]


def test_a_caller_that_does_not_say_is_a_visitor(sent, tmp_path, monkeypatch):
    import inspect

    assert inspect.signature(_orchestrator_class().talk_turn).parameters["speaker_is_owner"].default is False


# ----------------------------------------------------------------------------------------------------------
# The page
# ----------------------------------------------------------------------------------------------------------
JS = (ROOT / "helm_ui" / "static" / "helm_os.js").read_text(encoding="utf-8")
HTML = (ROOT / "helm_ui" / "static" / "helm_os.html").read_text(encoding="utf-8")


def test_every_talk_and_vault_request_of_the_page_carries_the_key():
    calls = re.findall(r'fetch\(api\("/api/fwsp_os/(?:vault/action|live_talk)"\), \{.{0,160}', JS, re.S)
    assert len(calls) == 7
    assert all("headers: withOwner(" in c for c in calls)


def test_the_key_never_goes_into_an_address_or_to_another_site():
    assert "X-HELM-Owner-Token" in JS
    assert not re.search(r"[?&](?:key|owner|token)=", JS)
    block = JS[JS.index("const SIGN_IN_SLOT"):JS.index("})();", JS.index("function ownerSignIn"))]
    assert "http" not in block and "console." not in block


def test_the_page_has_a_sign_in_that_hides_what_is_typed():
    block = JS[JS.index("function ownerSignIn"):]
    assert 'textContent: "Owner sign-in"' in block and 'type: "password"' in block
    assert ("helm_os.js?v=20261210b" in HTML or "helm_os.js?v=20261211" in HTML), "browsers must fetch the new script"


# ----------------------------------------------------------------------------------------------------------
# Every error answer has a request id
# ----------------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("body", ['{"text":"hi","n":1e999}', '{"text":'])
def test_an_early_error_answer_has_a_request_id(body):
    r = client.post("/api/studio/chat", content=body, headers={"Content-Type": "application/json"})
    assert r.status_code == 400
    assert re.fullmatch(r"[0-9a-f]{16}", r.headers.get("x-request-id") or "")


def test_a_blocked_route_has_a_request_id():
    r = client.post("/api/studio/start-gpu", json={})
    assert r.status_code == 403
    assert re.fullmatch(r"[0-9a-f]{16}", r.headers.get("x-request-id") or "")
