"""helm_os_contracts.py -- Machine-checked event & payload contract validator for HELM OS & Brain APIs.

Zero external dependencies; verifies every live /api/os/* payload and all valid/invalid fixtures under
contracts/os/ and contracts/brain/ on every AWS CodeBuild run.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List, Tuple

REPO_ROOT = Path(__file__).resolve().parent
CONTRACTS_ROOT = REPO_ROOT / "contracts"


def _type_matches(value: Any, expected: str) -> bool:
    if expected == "bool":
        return isinstance(value, bool)
    if expected == "int":
        return isinstance(value, int) and not isinstance(value, bool)
    if expected == "number":
        return isinstance(value, (int, float)) and not isinstance(value, bool)
    if expected == "str":
        return isinstance(value, str)
    if expected == "list":
        return isinstance(value, list)
    if expected == "dict":
        return isinstance(value, dict)
    return True


def load_contract_schema(domain: str, name: str) -> Dict[str, Any]:
    path = CONTRACTS_ROOT / domain / f"{name}.schema.json"
    if not path.is_file():
        raise FileNotFoundError(f"Missing contract schema: {path}")
    return json.loads(path.read_text(encoding="utf-8"))


def validate_payload_against_schema(payload: Any, schema: Dict[str, Any]) -> Tuple[bool, List[str]]:
    errors: List[str] = []
    if not isinstance(payload, dict):
        return False, ["Top-level payload must be a JSON object."]

    req = schema.get("required_fields") or {}
    for field, expected_type in req.items():
        if field not in payload:
            errors.append(f"Missing required field: {field}")
        elif not _type_matches(payload[field], expected_type):
            errors.append(f"Field '{field}' expected {expected_type}, got {type(payload[field]).__name__}")

    exact_schema = schema.get("exact_schema")
    if exact_schema and payload.get("schema") != exact_schema:
        errors.append(f"Schema mismatch: expected {exact_schema!r}, got {payload.get('schema')!r}")

    for list_field, min_len in (schema.get("min_list_len") or {}).items():
        val = payload.get(list_field)
        if isinstance(val, list) and len(val) < int(min_len):
            errors.append(f"Field '{list_field}' requires >= {min_len} items, got {len(val)}")

    for num_field in schema.get("non_negative_numbers") or []:
        val = payload.get(num_field)
        if _type_matches(val, "number") and float(val) < 0.0:
            errors.append(f"Field '{num_field}' must be >= 0, got {val}")

    for nest_field, nest_keys in (schema.get("required_nested_keys") or {}).items():
        obj = payload.get(nest_field)
        if isinstance(obj, dict):
            for nk in nest_keys:
                if nk not in obj:
                    errors.append(f"Nested object '{nest_field}' missing required key '{nk}'")

    for list_field, item_req in (schema.get("item_required_fields") or {}).items():
        items = payload.get(list_field)
        if not isinstance(items, list):
            continue
        for idx, item in enumerate(items):
            if not isinstance(item, dict):
                errors.append(f"{list_field}[{idx}] must be an object")
                continue
            for k, et in item_req.items():
                if k not in item:
                    errors.append(f"{list_field}[{idx}] missing required key '{k}'")
                elif not _type_matches(item[k], et):
                    errors.append(f"{list_field}[{idx}].{k} expected {et}, got {type(item[k]).__name__}")

    allowed_tags = set(schema.get("allowed_proof_tags") or [])
    if allowed_tags:
        for idx, node in enumerate(payload.get("nodes") or []):
            if isinstance(node, dict) and "colour_scale_tag" in node:
                if node["colour_scale_tag"] not in allowed_tags:
                    errors.append(f"nodes[{idx}].colour_scale_tag invalid: {node['colour_scale_tag']!r}")
        active = payload.get("active_topic")
        if isinstance(active, dict):
            for sec_name in ("cjt_transistors_top", "cas_resistors_per_floor", "cas_diodes", "cdab_diff_amps_top", "copper_traces_top64"):
                for idx, entry in enumerate(active.get(sec_name) or []):
                    if isinstance(entry, dict):
                        tag = entry.get("proof_tag")
                        if tag not in allowed_tags:
                            errors.append(f"active_topic.{sec_name}[{idx}].proof_tag invalid: {tag!r}")

    allowed_conn = set(schema.get("allowed_connection_statuses") or [])
    if allowed_conn:
        for idx, conn in enumerate(payload.get("connections") or []):
            if isinstance(conn, dict) and conn.get("status") not in allowed_conn:
                errors.append(f"connections[{idx}].status invalid: {conn.get('status')!r}")

    allowed_appr = set(schema.get("allowed_approval_statuses") or [])
    if allowed_appr:
        for idx, ap in enumerate(payload.get("pending_approvals") or []):
            if isinstance(ap, dict) and ap.get("status") not in allowed_appr:
                errors.append(f"pending_approvals[{idx}].status invalid: {ap.get('status')!r}")

    allowed_epi = set(schema.get("allowed_epistemic_states") or [])
    if allowed_epi:
        for idx, rec in enumerate(payload.get("records") or []):
            if isinstance(rec, dict):
                st = rec.get("epistemic_state")
                if st not in allowed_epi:
                    errors.append(f"records[{idx}].epistemic_state invalid: {st!r}")
                ev = str(rec.get("source_evidence_ref") or "").strip()
                if not ev:
                    errors.append(f"records[{idx}].source_evidence_ref must be non-empty")
                if st == "VERIFIED_FACT" and len(ev) < 6:
                    errors.append(f"records[{idx}] VERIFIED_FACT requires concrete source_evidence_ref")

    return (len(errors) == 0), errors


def validate_contract(domain: str, name: str, payload: Any) -> Tuple[bool, List[str]]:
    return validate_payload_against_schema(payload, load_contract_schema(domain, name))


def audit_all_contract_fixtures() -> Dict[str, Any]:
    """Run every valid and intentionally invalid fixture under contracts/os and contracts/brain."""
    mapping = [
        ("os", "live_graph", "live_graph_valid.json", "live_graph_missing_nodes.json"),
        ("os", "connections_status", "connections_valid.json", "connections_fake_state.json"),
        ("os", "cost_ledger_and_approvals", "cost_ledger_valid.json", "cost_ledger_negative_cost.json"),
        ("brain", "pcba_schematic", "pcba_schematic_valid.json", "pcba_schematic_untagged_wire.json"),
        ("brain", "memory_provenance", "memory_provenance_valid.json", "memory_provenance_bluff_fact.json"),
    ]
    results = []
    all_ok = True
    for domain, name, valid_fn, invalid_fn in mapping:
        schema = load_contract_schema(domain, name)
        v_obj = json.loads((CONTRACTS_ROOT / domain / "valid" / valid_fn).read_text(encoding="utf-8"))
        inv_obj = json.loads((CONTRACTS_ROOT / domain / "invalid" / invalid_fn).read_text(encoding="utf-8"))
        v_ok, v_err = validate_payload_against_schema(v_obj, schema)
        inv_ok, inv_err = validate_payload_against_schema(inv_obj, schema)
        pair_ok = bool(v_ok and (not inv_ok))
        if not pair_ok:
            all_ok = False
        results.append({
            "domain": domain,
            "contract": name,
            "valid_fixture_passed": v_ok,
            "valid_errors": v_err,
            "invalid_fixture_rejected": (not inv_ok),
            "invalid_rejection_reasons": inv_err,
            "pair_ok": pair_ok,
        })
    return {
        "ok": all_ok,
        "contracts_total": len(results),
        "contracts_passed": sum(1 for r in results if r["pair_ok"]),
        "results": results,
    }
