"""Choose the next action for one illustration. The calling agent owns rendering and QA."""
import json
import sys
from pathlib import Path

from validate_style_receipt import validate, nonempty

MAX_CALLS = 4  # Original plus three retries shared across failure types.


def decide(job):
    """Use the complete private attempt history. Only RETRY permits another call."""
    def result(action, reason):
        return {"action": action, "reason": reason}

    def hold(reason):
        return result("HOLD", reason)

    if not isinstance(job, dict):
        return hold("Expected an illustration record.")
    history = job.get("attempts")
    if not isinstance(history, list) or not history:
        return hold("Record the original submission first.")
    limit = job.get("max_calls", MAX_CALLS)
    if type(limit) is not int or not 1 <= limit <= MAX_CALLS:
        return hold("Use the authorized call limit, between one and four.")
    if len(history) > limit:
        return hold("Attempt history exceeds the authorized limit.")
    ids = set()
    scope = None
    failures = 0
    policy_revisions = 0
    for i, event in enumerate(history):
        if not isinstance(event, dict) or not nonempty(event.get("id")) or event["id"] in ids:
            return hold("Every submission needs a distinct attempt ID.")
        ids.add(event["id"])
        kind = event.get("outcome")
        if kind == "image":
            receipt = event.get("receipt")
            errors = validate(receipt)
            if errors:
                return hold("Complete or correct the image receipt. " + " ".join(errors))
            key = tuple(receipt[k] for k in ("scope", "scene_id", "preset", "provider",
                                             "repository_commit", "mode"))
            if scope is not None and key != scope:
                return hold("Reconcile the changed scene, provider, policy or preset.")
            scope = key
            if receipt["mode"] == "batch" and (
                    not nonempty(receipt.get("lock_revision")) or
                    receipt.get("lock_compatible") is not True):
                return hold("Revalidate the pilot and lock before batch work.")
            if receipt["disposition"] == "PASS":
                if i != len(history) - 1:
                    return hold("Unexpected submissions after a passing candidate.")
                return result("READY_FOR_REVIEW", "Internal QA passed. Preserve author approval gates.")
            if receipt["disposition"] == "BLOCKED":
                return hold("Resolve missing evidence and reassess the existing image first.")
            failures += 1
            if failures == 1 and receipt["disposition"] == "REVIEW":
                strategy = "targeted_correction"
            elif failures < 3:
                strategy = "recheck_references_and_regenerate"
            else:
                strategy = "fresh_generation"
        elif kind == "safety":
            policy_revisions += 1
            if policy_revisions > 1:
                return hold("Repeated safety refusal. Stop this illustration.")
            if (event.get("revision_permitted") is not True or
                    not nonempty(event.get("specific_issue")) or
                    event["specific_issue"].strip().lower() in
                    {"other", "unknown", "unspecified", "moderation_blocked"}):
                return hold("No specific correctable safety issue or permission to revise.")
            strategy = "substantive_compliant_revision"
        elif kind in ("invalid_request", "transient"):
            if event.get("confirmed_no_output") is not True:
                return hold("Reconcile the provider result before resubmitting.")
            if kind == "invalid_request" and not nonempty(event.get("specific_issue")):
                return hold("Identify the request error before editing.")
            strategy = "repair_request" if kind == "invalid_request" else "retry_after_backoff"
        else:
            return hold("Unknown or unresolved outcome. Check for an existing result.")
        if i + 1 < len(history):
            if not cleared(event.get("next"), strategy):
                return hold("Missing prior retry checks. Reconcile the attempt history.")
    if len(history) >= limit:
        return hold("Call limit reached. Preserve best candidate and unresolved issues.")
    if job.get("retry_authorized") is not True:
        return hold("The current scope does not authorize another submission.")
    if not cleared(history[-1].get("next"), strategy):
        return result("PREPARE", strategy)
    return result("RETRY", strategy)


def cleared(plan, strategy):
    return (isinstance(plan, dict) and plan.get("strategy") == strategy
            and nonempty(plan.get("change"))
            and plan.get("scope_preserved") is True
            and plan.get("preflight_passed") is True
            and plan.get("provider_compliant") is True
            and (strategy != "substantive_compliant_revision"
                 or plan.get("issue_resolved") is True))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Usage: python3 retry_decision.py PRIVATE_JOB.json")
    try:
        decision = decide(json.loads(Path(sys.argv[1]).read_text(encoding="utf-8")))
    except (OSError, ValueError, TypeError) as exc:
        sys.exit(str(exc))
    print(json.dumps(decision))
    sys.exit(0 if decision["action"] in ("RETRY", "READY_FOR_REVIEW") else 1)
