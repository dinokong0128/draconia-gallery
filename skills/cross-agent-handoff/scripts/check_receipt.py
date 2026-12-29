"""Offline guard for declared evidence. No I/O beyond reading supplied JSON files.

Production callers must authenticate transport, verify live sources, and atomically
reserve a private terminal slot. A READY result is not authority or delivery.
"""
import argparse
import json
import re
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def schema_ok(value, schema):
    """Evaluate only the JSON Schema keywords used by these two bundled schemas."""
    if "const" in schema and (type(value) is not type(schema["const"]) or value != schema["const"]):
        return False
    if "enum" in schema and value not in schema["enum"]:
        return False
    kind = schema.get("type")
    if kind and type(value) is not {"object": dict, "string": str, "boolean": bool,
                                     "integer": int}[kind]:
        return False
    if isinstance(value, str):
        if len(value.strip()) < schema.get("minLength", 0):
            return False
        if "pattern" in schema and not re.fullmatch(schema["pattern"], value):
            return False
        if schema.get("format") == "date-time":
            try:
                parse_time(value)
            except (ValueError, TypeError):
                return False
    if type(value) is int and not schema.get("minimum", value) <= value <= schema.get("maximum", value):
        return False
    if isinstance(value, dict):
        props = schema.get("properties", {})
        if any(k not in value for k in schema.get("required", [])):
            return False
        if schema.get("additionalProperties") is False and set(value) - set(props):
            return False
        if any(not schema_ok(value[k], sub) for k, sub in props.items() if k in value):
            return False
    if "not" in schema and schema_ok(value, schema["not"]):
        return False
    if "anyOf" in schema and not any(schema_ok(value, sub) for sub in schema["anyOf"]):
        return False
    if "allOf" in schema and not all(schema_ok(value, sub) for sub in schema["allOf"]):
        return False
    if "if" in schema:
        key = "then" if schema_ok(value, schema["if"]) else "else"
        if key in schema and not schema_ok(value, schema[key]):
            return False
    return True


def parse_time(value):
    # Require an explicit timezone; never compare local ambiguous timestamps.
    dt = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if dt.tzinfo is None or "T" not in value:
        raise ValueError("timezone required")
    return dt


def check(assignment, receipt, observed, now=None):
    """observed is independently collected by caller, never copied from receipt.

    terminal_slot: unclaimed, reserved, delivered or uncertain. READY does NOT
    reserve it. Caller must perform atomic claim and recheck before native return.
    """
    def outcome(action, reason):
        return {"action": action, "reason": reason}

    for name, value in (("assignment", assignment), ("receipt", receipt)):
        schema = json.loads((ROOT / "schemas" / (name + ".schema.json")).read_text())
        if not schema_ok(value, schema):
            return outcome("HOLD", "invalid " + name + " schema")
    if not isinstance(observed, dict):
        return outcome("HOLD", "missing independent evidence")
    a, r, o = assignment, receipt, observed
    now = now or datetime.now(timezone.utc)
    if now >= parse_time(a["expires_at"]):
        return outcome("HOLD", "assignment expired")
    for key in ("assignment_id", "profile", "synthetic", "target_ref"):
        if a[key] != r[key]:
            return outcome("HOLD", "receipt mismatch: " + key)
    for key in ("workspace_id", "channel_id", "thread_id", "origin_binding", "target_ref"):
        if a[key] != o.get(key):
            return outcome("HOLD", "observed mismatch: " + key)
    terminal = r["status"] not in ("IN_PROGRESS", "CHANGES_REQUIRED")
    expected_sender = a["terminal_reporter_id"] if terminal else a["recipient_id"]
    if expected_sender != o.get("actual_sender_id"):
        return outcome("HOLD", "untrusted sender")
    for key in ("authorization_verified", "policy_verified", "receipt_verified"):
        if o.get(key) is not True:
            return outcome("HOLD", "missing evidence: " + key)
    if r["revision"] != o.get("current_revision") or a["revision"] != r["revision"]:
        return outcome("HOLD", "stale or unenrolled revision")
    if o.get("synthetic") is not a["synthetic"]:
        return outcome("HOLD", "synthetic scope mismatch")
    count, limit = ("rounds_used", "max_rounds") if a["profile"] == "pr-review" else ("calls_used", "max_calls")
    if type(o.get(count)) is not int or r[count] != o[count] or r[count] > a[limit]:
        return outcome("HOLD", "unverified or exhausted budget")
    if r["status"] in ("IN_PROGRESS", "CHANGES_REQUIRED"):
        return outcome("WAIT", "nonterminal; never return owner acceptance")
    if o.get("terminal_slot") != "unclaimed":
        return outcome("HOLD", "terminal slot already claimed or uncertain; reconcile")
    if r["status"] != "OWNER_ACCEPTANCE_REQUIRED":
        if o.get("blocker_verified") is not True or r["verdict"] != "HOLD":
            return outcome("HOLD", "unverified terminal blocker")
        return outcome("READY", "verified blocker; atomic claim and live recheck required")
    if o.get("blocking_findings_resolved") is not True or o.get("independent_review_passed") is not True:
        return outcome("HOLD", "review not independently verified")
    if a["profile"] == "pr-review":
        if o.get("actual_reviewer_id") != a["recipient_id"]:
            return outcome("HOLD", "unverified independent reviewer identity")
        if not (r["reviewed_head"] == r["ci_head"] == r["revision"] == o.get("reviewed_head") == o.get("ci_head")
                and o.get("ci") == "success"):
            return outcome("HOLD", "exact-head review or applicable CI not green")
    else:
        if not (r["candidate_id"] == o.get("candidate_id") and r["candidate_sha256"] == o.get("candidate_sha256")
                and r["revision"] == r["candidate_sha256"]
                and o.get("domain_action") == "READY_FOR_REVIEW"
                and o.get("domain_validators_passed") is True
                and o.get("shared_budget_verified") is True):
            return outcome("HOLD", "candidate, domain decision or shared budget not verified")
    return outcome("READY", "synthetic; no real approval" if a["synthetic"] else
                   "owner acceptance required; atomic claim and live recheck required")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for field in ("assignment", "receipt", "observed"):
        parser.add_argument(field, type=Path)
    args = parser.parse_args()
    try:
        result = check(*(json.loads(getattr(args, field).read_text()) for field in ("assignment", "receipt", "observed")))
    except (ValueError, OSError, TypeError):
        result = {"action": "HOLD", "reason": "unreadable or invalid private input"}
    print(json.dumps(result))
