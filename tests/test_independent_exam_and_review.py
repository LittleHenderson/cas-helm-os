"""Local contract tests use synthetic fragments and mock transports only."""
import hashlib
import json
from types import SimpleNamespace

import pytest

import helm_exact_teachers as providers
import helm_higher_self_bridge as bridge
import helm_lantern_diagnostics as diag
import helm_redteam_and_build_teams as teams
import helm_safe_http as http


@pytest.fixture
def private(monkeypatch):
    for k in ("HELM_EXECUTION_MODE", "HELM_CAPSULES_ONLY", "HELM_PUBLIC_MODE", "HELM_MODEL_STUDIO_WORKSPACE_ID"):
        monkeypatch.delenv(k, raising=False)
    monkeypatch.setenv("DEEPSEEK_API_KEY", "fixture-only-direct")
    monkeypatch.setenv("HELM_DASHSCOPE_API_KEY", "fixture-only-studio")
    monkeypatch.setattr(bridge, "_get_bedrock_client", lambda: pytest.fail("unexpected model substitution"))
    monkeypatch.setattr(http, "safe_http_json", lambda *a, **k: pytest.fail("unexpected connection"))
    return [{"role": "user", "content": "sample"}]


def response(model):
    return {"model": model, "usage": {"prompt_tokens": 4, "completion_tokens": 3, "total_tokens": 7},
            "choices": [{"finish_reason": "stop", "message": {"role": "assistant", "content": "fixture reply"}}]}


@pytest.mark.parametrize("name,wire,host", [
    ("DeepSeek-V4.1-Flash-1214", "deepseek-flash", "api.deepseek.com"),
    ("Qwen4-Max", "qwen4-max", "dashscope-intl.aliyuncs.com"),
    ("Qwen3.8-Max", "qwen3.8-max", "dashscope-intl.aliyuncs.com"),
])
def test_exact_model_no_substitution(monkeypatch, private, name, wire, host):
    calls = []

    def mock(url, **kwargs):
        calls.append(url)
        assert kwargs["allowed_hosts"] == (host,) and url.startswith("https://" + host + "/")
        assert kwargs["payload"]["model"] == wire and kwargs["payload"]["max_tokens"] == 24576
        assert kwargs["headers"]["Authorization"].endswith("direct" if wire == "deepseek-flash" else "studio")
        return 200, response(wire)

    monkeypatch.setattr(http, "safe_http_json", mock)
    r = bridge.call_senior_council(system_prompt="", messages=private, provider=name,
                                   max_tokens=24576, skip_governance=True)
    assert len(calls) == 1 and r["ok"] and r["returned_model"] == wire
    assert not r["approved_for_training"] and not r["fallback_used"] and not r["solo_helm"]
    assert r["provider_answer_sha256"] == hashlib.sha256(b"fixture reply").hexdigest()
    assert "fixture-only" not in json.dumps(r)


@pytest.mark.parametrize("issue", ["changed_model", "missing_model", "fallback", "too_long",
                                    "length_stop", "usage", "empty", "provider_error", "connection"])
def test_reject_uncertain_answers_without_fallback(monkeypatch, private, issue):
    seen = []

    def mock(url, **kwargs):
        seen.append(url)
        r = response("qwen4-max")
        if issue == "changed_model":
            r["model"] = "qwen3.8-max"
        if issue == "missing_model":
            r.pop("model")
        if issue == "fallback":
            r["fallback"] = True
        if issue == "length_stop":
            r["choices"][0]["finish_reason"] = "length"
        if issue == "too_long":
            r["usage"] = {"prompt_tokens": 4, "completion_tokens": 6, "total_tokens": 10}
        if issue == "usage":
            r["usage"]["total_tokens"] = 88
        if issue == "empty":
            r["choices"] = []
        if issue == "provider_error":
            return 401, {"error": "fixture-only-studio"}
        if issue == "connection":
            raise OSError("fixture-only-studio")
        return 200, r

    monkeypatch.setattr(http, "safe_http_json", mock)
    r = bridge.call_senior_council(system_prompt="", messages=private, provider="Qwen4-Max",
                                   max_tokens=5, skip_governance=True)
    assert len(seen) == 1 and not r["ok"] and not r["fallback_used"] and not r.get("text")
    assert "fixture-only" not in json.dumps(r)


def test_invalid_routes_and_bad_inputs_never_leave_the_machine(monkeypatch, private):
    for model in ("Qwen4-Max-Unavailable", "qwen3.8-typo", "deepseek-v4.1-preview",
                  "unlisted", "Kimi-K3.1-typo", "deepseek-flash-latest", "DeepSeek-V4.2"):
        assert not bridge.call_senior_council(system_prompt="", messages=private, provider=model)["ok"]
        assert not bridge.call_deepseek_council_seat(system_prompt="", messages=private, seat_id=model)["ok"]
    for cap in (True, "123", 0, -1, providers.LIMIT + 1):
        assert providers.consult("qwen4_max", "", private, cap)["error"] == "OUT_OF_RANGE"
    for m in ([], [None], [{"role": "tool", "content": "invalid"}]):
        assert not bridge.call_senior_council(system_prompt="", messages=m, provider="qwen4-max")["ok"]
    monkeypatch.setenv("HELM_MODEL_STUDIO_WORKSPACE_ID", "invalid/hostname")
    assert providers.consult("qwen38_max", "", private, 50)["error"] == "INVALID_WORKSPACE"
    monkeypatch.setenv("HELM_PUBLIC_MODE", "1")
    for key in providers.MODEL_IDS:
        assert providers.consult(key, "", private, 50)["error"] == "PRIVATE_ACCESS_ONLY"
        assert bridge.call_bedrock_council_seat(seat_id=key, system_prompt="", messages=private)["error"] == "WRONG_PROVIDER"
    status = bridge.get_senior_council_status()
    assert "fixture-only" not in json.dumps(status)
    assert not any(s["verified"] or s["distillation_allowed"] for s in status["seats"])


@pytest.mark.parametrize("mode", ["CAPSULES_ONLY", "HELM LOWER SELF — CAPSULES ONLY"])
def test_exam_stops_all_direct_council_calls_even_when_configured(monkeypatch, private, mode):
    monkeypatch.setenv("HELM_EXECUTION_MODE", mode)
    monkeypatch.setenv("HELM_KIMI_K3_API_KEY", "fixture-only")
    for k in providers.MODEL_IDS:
        assert providers.consult(k, "", private, 20)["error"] == "DISCONNECTED_BY_EXAM"
    for f in (bridge.call_higher_self, bridge.call_kimi_k3, bridge.call_deepseek_council_seat):
        assert f(system_prompt="", user_prompt="test")["error"] == "DISCONNECTED_BY_EXAM"
    for k in ("auto", "kimi_k3", "amazon_ergo", "qwen4-max", "deepseek-flash"):
        assert bridge.call_senior_council(provider=k, system_prompt="", messages=private)["error"] == "DISCONNECTED_BY_EXAM"
        assert bridge.build_studio_app_via_higher_self("test", provider=k)["error"] == "DISCONNECTED_BY_EXAM"
    assert bridge.call_bedrock_council_seat(seat_id="amazon_ergo", system_prompt="", messages=private)["error"] == "DISCONNECTED_BY_EXAM"
    assert bridge.autofix_html_app_with_lantern("test")["error"] == "DISCONNECTED_BY_EXAM"


def test_js_parser_handles_regex_nested_templates_and_real_syntax_errors():
    assert diag._check_js_balance(r"const x = /[(){}]/g; const y = `a ${`b`}`;") == (True, "")
    line, msg = diag._javascript_parse_error("const stable = 2;\nconst broken = ;")
    assert line == 2 and msg
    assert not diag._check_js_balance("if (true) {")[0]


def test_unavailable_scanner_or_stale_source_cannot_certify(monkeypatch):
    orch = teams.HELMRedTeamAndBuildOrchestrator()
    monkeypatch.setattr(diag, "_REAL_LANTERN_AVAILABLE", False)
    orig = "<p>untrusted fragment</p>"
    r = diag.diagnose_html_app(orig)
    assert r["scan_complete"] is False and r["passed"] is False and r["grade"] == "UNAVAILABLE"
    assert not r["score_valid"] and not r["runtime_tested"] and r["visual_score"] is None
    stale = dict(r, source_sha256="a" * 64, passed=True, scan_complete=True, real_lantern_active=True,
                 score_valid=True, ok=True, findings=[])
    failure = bridge.autofix_html_app_with_lantern(orig, initial_report=stale)
    assert not failure["ok"] and failure["html"] == "" and failure["repaired"] is False
    monkeypatch.setattr(diag, "diagnose_html_app", lambda *a, **kw: stale)
    scan = orch.run_fullstack_redteam(orig)
    assert not scan["ok"] and not scan["passed"] and not scan["score_valid"] and scan["grade"] == "UNAVAILABLE"


def test_broken_lantern_export_and_missing_findings_are_rejected(monkeypatch, tmp_path):
    def broken(repo, target, **kwargs):
        for name, data in (("security", {"findings": [], "counts": dict(critical=1, high=0, low=0, medium=0)}),
                           ("readiness", {"score": 100}), ("graph", {"nodes": [], "edges": []})):
            (target / (name + ".json")).write_text(json.dumps(data))
        return {}
    monkeypatch.setattr(diag, "_REAL_LANTERN_AVAILABLE", True)
    monkeypatch.setattr(diag, "_LANTERN_PIPELINE", SimpleNamespace(analyze=broken))
    out = diag._run_real_lantern_on_dir(tmp_path)
    assert not out["available"] and out["error"] == "ValueError"
    assert not diag.diagnose_code_files({"same.py": "x=0", "../unsafe.txt": "x"})["ok"]


def test_exact_seat_with_legacy_opt_in_still_checks_all_receipts(private, monkeypatch):
    def wrong(*args, **kwargs):
        return 200, response("deepseek-v4")

    monkeypatch.setattr(http, "safe_http_json", wrong)
    out = bridge.call_deepseek_council_seat(system_prompt="", messages=private,
                seat_id="deepseek-flash", allow_legacy_fallback=True)
    assert not out["ok"] and out["error"] == "MODEL_MISMATCH" and not out["fallback_used"]
    monkeypatch.setenv("HELM_PUBLIC_MODE", "1")
    assert bridge.call_deepseek_council_seat(system_prompt="", messages=private,
                seat_id="deepseek-flash", allow_legacy_fallback=True)["error"] == "PRIVATE_ACCESS_ONLY"


def test_unusable_import_does_not_advertise_lantern(monkeypatch):
    def broken(*args, **kwargs):
        raise ValueError("unavailable")

    monkeypatch.setattr(diag, "_LANTERN_PIPELINE", SimpleNamespace(analyze=broken))
    monkeypatch.setattr(diag, "_REAL_LANTERN_AVAILABLE", True)
    monkeypatch.setattr(diag, "_REAL_LANTERN_VERSION", "test")
    assert not diag.scanner_ready()
    assert teams.get_redteam_and_build_orchestrator().status()["status"] == "SCANNER_UNAVAILABLE"
    out = diag.diagnose_html_app("<html></html>")
    assert not out["real_lantern_version"] and out["score_valid"] is False


def test_lantern_identifies_real_host_mismatch_without_rewriting_source():
    fragment = '<form><input id="entry"><button id="entry">Go</button></form><script>const sample = ;</script>'
    r = diag.diagnose_html_app(fragment)
    assert {"HL-FORM-SANDBOX", "HL-DUPLICATE-ID", "HL-JS-SYNTAX"} <= {f["rule"] for f in r["findings"]}
    assert r["source_sha256"] == hashlib.sha256(fragment.encode()).hexdigest() and not r["passed"]
    assert not r["runtime_tested"] and r["visual_score"] is None


def test_authenticated_review_paths_are_static_and_never_change_source(monkeypatch):
    import secrets
    from fastapi.testclient import TestClient
    import helm_public_cloud_app

    monkeypatch.setenv("HELM_PUBLIC_MODE", "1")
    monkeypatch.delenv("HELM_UNFETTERED_ACCESS", raising=False)
    nonce = secrets.token_hex(24)
    monkeypatch.setenv("HELM_OWNER_APPROVAL_TOKEN", nonce)
    client = TestClient(helm_public_cloud_app.app)
    root = "/api/fwsp_os/teams/"
    doc = {"code": "<p>First audit fixture</p>"}
    assert client.post(root + "build_and_audit", json=doc).status_code in (401, 403)
    client.headers["X-HELM-Owner-Token"] = nonce
    for item in ({"code": ""}, {"code": 7}, {"code": "x" * 250001}, {"revision": "text"}):
        assert client.post(root + "build_and_audit", json=item).status_code in (413, 422)
    assert client.post(root + "redteam", content="[").status_code == 400
    doc["revision"] = "<p>Second audit fixture</p>"
    assert client.post(root + "redteam", json=doc).status_code == 422
    response = client.post(root + "build_and_audit", json=doc)
    assert response.status_code == 200 and "no-store" in response.headers["cache-control"]
    result = response.json()
    assert result["source"] == "local_app_runner"
    assert not result["source_changed_by_builder"] and not result["closed_loop_passed"]
    assert "patched_code" not in result and nonce not in response.text
    if diag._REAL_LANTERN_AVAILABLE:
        assert result["ok"] and result["scan_complete"] and result["proposal_only"]
        assert result["original_sha256"] == hashlib.sha256(doc["code"].encode()).hexdigest()
        assert result["revision_sha256"] == hashlib.sha256(doc["revision"].encode()).hexdigest()
        assert not result["runtime_tested"] and result["neural_calls"] == 0
        assert not result["static_recheck_passed"] and not result["solo_helm"]
    else:
        assert not result["ok"] and not result["scan_complete"]
