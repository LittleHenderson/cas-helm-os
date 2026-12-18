"""Exact Senior Council routes. Metadata is never evidence of an actual call.

Consultation only. The private acquisition worker verifies terms, controls
cost and binds raw data to authorship separately. A chat response, even a
valid one, cannot be ingested by presenting a provider name.
"""
from __future__ import annotations

import hashlib
import os
import re
import time

MODEL_IDS = {
    "deepseek_v4_1_flash": "deepseek-flash",
    "qwen4_max": "qwen4-max",
    "qwen38_max": "qwen3.8-max",
}

_ALIASES = {
    **{name: name for name in MODEL_IDS},
    **{wire: name for name, wire in MODEL_IDS.items()},
    "deepseek-v4.1-flash-1214": "deepseek_v4_1_flash",
    "deepseek-ai/deepseek-v4.1-flash-1214": "deepseek_v4_1_flash",
    "v4.1-flash": "deepseek_v4_1_flash",
    "qwen3_8_max": "qwen38_max",
    "qwen38-max": "qwen38_max",
}
_LABELS = {
    "deepseek_v4_1_flash": "DeepSeek-V4.1-Flash-1214",
    "qwen4_max": "Qwen4-Max",
    "qwen38_max": "Qwen3.8-Max",
}
LIMIT = 65_536


def identify(value: str) -> str:
    return _ALIASES.get(str(value or "").strip().lower(), "")


def isolated() -> bool:
    return (os.environ.get("HELM_EXECUTION_MODE", "").strip().upper() in
            {"CAPSULES_ONLY", "HELM LOWER SELF — CAPSULES ONLY"}
            or os.environ.get("HELM_CAPSULES_ONLY", "").strip().lower() in {"true", "1", "yes"})


def _route(seat: str):
    if seat == "deepseek_v4_1_flash":
        secret = os.environ.get("DEEPSEEK_API_KEY") or os.environ.get("HELM_DEEPSEEK_API_KEY") or ""
        return "api.deepseek.com", "/chat/completions", secret.strip()
    if seat not in ("qwen4_max", "qwen38_max"):
        return "", "", ""
    secret = os.environ.get("HELM_DASHSCOPE_API_KEY") or os.environ.get("DASHSCOPE_API_KEY") or ""
    workspace = os.environ.get("HELM_MODEL_STUDIO_WORKSPACE_ID", "").strip()
    if workspace and not re.fullmatch("[a-z0-9][a-z0-9-]{0,61}[a-z0-9]", workspace):
        return "", "", ""
    # Alibaba Cloud Model Studio international service in Singapore.
    host = f"{workspace}.ap-southeast-1.maas.aliyuncs.com" if workspace else "dashscope-intl.aliyuncs.com"
    return host, "/compatible-mode/v1/chat/completions", secret.strip()


def describe(seat: str) -> dict:
    if seat not in MODEL_IDS:
        raise KeyError("Unknown teacher")
    deep = seat == "deepseek_v4_1_flash"
    # Configuration is a local observation. Never publish which keys are present.
    if isolated():
        state = "DISCONNECTED_BY_EXAM"
    elif os.environ.get("HELM_PUBLIC_MODE") == "1":
        state = "PRIVATE_ACCESS_ONLY"
    else:
        host, _, key = _route(seat)
        state = "INVALID_WORKSPACE" if not host else ("CONFIGURED_UNTESTED" if key else "NEEDS_CREDENTIAL")
    return {"id": seat, "name": _LABELS[seat], "model_id": MODEL_IDS[seat],
            "transport": "deepseek_direct" if deep else "alibaba_model_studio",
            "role": "SENIOR_COUNCIL", "max_tokens": LIMIT, "status": state,
            "provider_family": "deepseek" if deep else "qwen",
            "license": "DeepSeek Open Platform Terms 4.2" if deep else "Alibaba Cloud Model Studio Terms",
            "training_review": "DIRECT_OUTPUT_SCOPE_REQUIRED" if deep else "COMPETITIVE_USE_REVIEW_REQUIRED",
            "distillation_allowed": False, "allow_fallback": False, "bedrock_verified_usw2": False}


def consult(seat: str, system: str, messages: list, max_tokens: int) -> dict:
    """Never forward a credential to another provider, follow redirects, or fall through."""
    info = describe(seat)
    result = dict(ok=False, seat_id=seat, provider=info["transport"], transport=info["transport"],
                  model_id=info["model_id"], requested_model=info["name"], fallback_used=False,
                  approved_for_training=False, solo_helm=False)
    if info["status"] != "CONFIGURED_UNTESTED":
        return dict(result, error=info["status"])
    if type(max_tokens) is not int or not 1 <= max_tokens <= LIMIT:
        return dict(result, error="OUT_OF_RANGE")
    if type(system) is not str or not isinstance(messages, list) or not messages or not all(
                               isinstance(m, dict) and m.get("role") in ("user", "assistant")
                               and type(m.get("content")) is str and m["content"].strip() for m in messages):
        return dict(result, error="INVALID_CONVERSATION")
    host, path, key = _route(seat)
    content = [{"role": "system", "content": system}] if system else []
    content += [{"role": m["role"], "content": m["content"]} for m in messages]
    if sum(len(m["content"].encode()) for m in content) > 256_000:
        return dict(result, error="REQUEST_TOO_LARGE")
    start = time.monotonic_ns()
    try:
        from helm_safe_http import safe_http_json
        status, body = safe_http_json(
            "https://" + host + path, method="POST",
            headers={"Authorization": "Bearer " + key}, allowed_hosts=(host,),
            payload={"model": info["model_id"], "messages": content, "stream": False,
                     "max_tokens": max_tokens}, timeout=450, max_bytes=8_388_608)
    except Exception as exc:
        return dict(result, error="PROVIDER_UNAVAILABLE", error_type=type(exc).__name__)
    if status != 200 or not isinstance(body, dict) or "error" in body:
        return dict(result, error="PROVIDER_REJECTED", http_status=status)
    returned = body.get("model")
    valid_names = {info["model_id"], info["name"]}
    if not isinstance(returned, str) or returned not in valid_names or body.get("fallback") or body.get("fallback_model"):
        return dict(result, error="MODEL_MISMATCH")
    choices = body.get("choices")
    if not isinstance(choices, list) or len(choices) != 1 or not isinstance(choices[0], dict):
        return dict(result, error="INVALID_RESPONSE")
    answer = choices[0]
    message = answer.get("message")
    if (answer.get("finish_reason") != "stop" or not isinstance(message, dict)
            or message.get("role") != "assistant" or message.get("tool_calls")):
        return dict(result, error="INCOMPLETE")
    text = message.get("content")
    usage = body.get("usage")
    if type(text) is not str or not text.strip() or key in text or not isinstance(usage, dict):
        return dict(result, error="INCOMPLETE_RESPONSE")
    x, y = usage.get("prompt_tokens"), usage.get("completion_tokens")
    if (type(x) is not int or type(y) is not int or type(usage.get("total_tokens")) is not int
            or x < 1 or not 1 <= y <= max_tokens
            or usage.get("total_tokens") != x + y):
        return dict(result, error="INVALID_METERING")
    return dict(result, ok=True, text=text, returned_model=returned, stop_reason="stop",
                provider_answer_sha256=hashlib.sha256(text.encode()).hexdigest(),
                input_tokens=x, output_tokens=y, elapsed_ms=(time.monotonic_ns()-start)/1_000_000)
