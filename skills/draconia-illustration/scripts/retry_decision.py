"""Choose the next action for one illustration. The calling agent owns rendering and QA."""
import json
import sys
from pathlib import Path

from validate_style_receipt import validate, nonempty, hex_id

GENERIC_ISSUES = {"", "other", "unknown", "unspecified", "moderation_blocked"}
UNCHANGED = "retry_unchanged"
REVISE = "debug_and_revise"
MAX_CALLS = 4  # Original plus three retries shared across failure types.


def handoff_job(jobs, sender_id, assignment_id, *, authorized, max_calls=MAX_CALLS):
    """Select a receiving job under the caller's per-scene lock. Never dispatch."""
    if authorized is not True or not isinstance(jobs, dict):
        raise ValueError("Check handoff authority and scene record")
    if not (nonempty(sender_id) and nonempty(assignment_id)
            and sender_id in jobs and sender_id != assignment_id):
        raise ValueError("Check assignment IDs")
    if type(max_calls) is not int or not 1 <= max_calls <= MAX_CALLS:
        raise ValueError("Check author limit")
    if assignment_id in jobs:
        job = jobs[assignment_id]
        if job.get("sender_id") != sender_id or job.get("max_calls") != max_calls:
            raise ValueError("Reconcile assignment conflict")
        return job
    job = dict(sender_id=sender_id, attempts=[], max_calls=max_calls,
               retry_authorized=max_calls > 1)
    jobs[assignment_id] = job
    return job


def decide(job):
    """Use the current assignment’s complete private attempt history. Only RETRY permits another call."""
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
    refusals = 0
    specific = False
    rejected_prompts = set()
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
            refusals += 1
            if specific:
                return hold("Stop after a specific refusal recovery.")
            if event.get("retry_permitted", True) is not True:
                return hold("The provider disallows another submission.")
            issue = event.get("specific_issue")
            if issue is not None and not isinstance(issue, str):
                return hold("Check the provider's rejection details.")
            if (issue or "").strip().lower() in GENERIC_ISSUES:
                if event.get("confirmed_no_output") is not True:
                    return hold("Reconcile the provider result before resubmitting.")
                prompt = event.get("prompt")
                rejected_prompts.add(" ".join(prompt.split()) if nonempty(prompt) else "")
                strategy = UNCHANGED if refusals == 1 else REVISE
                if strategy == REVISE:
                    if event.get("revision_permitted") is False or "" in rejected_prompts:
                        return hold("Verify revision permission and complete prompt history.")
                    plan = event.get("next")
                    if isinstance(plan, dict) and nonempty(plan.get("prompt")):
                        if " ".join(plan["prompt"].split()) in rejected_prompts:
                            return hold("Revised prompt repeats a rejected prompt.")
            elif refusals == 1 and event.get("revision_permitted") is True:
                specific = True
                strategy = "substantive_compliant_revision"
            else:
                return hold("A specific refusal requires permission to revise.")
        elif kind in ("invalid_request", "transient"):
            if event.get("confirmed_no_output") is not True:
                return hold("Reconcile the provider result before resubmitting.")
            if kind == "invalid_request" and not nonempty(event.get("specific_issue")):
                return hold("Identify the request error before editing.")
            strategy = "repair_request" if kind == "invalid_request" else "retry_after_backoff"
        else:
            return hold("Unknown or unresolved outcome. Check for an existing result.")
        if i + 1 < len(history):
            if not cleared(event, strategy):
                return hold("Missing prior retry checks. Reconcile the attempt history.")
            if strategy == REVISE:
                following = history[i + 1]
                plan = event["next"]
                if (not isinstance(following, dict)
                        or following.get("request_sha256") != plan["request_sha256"]
                        or following.get("prompt") != plan["prompt"]):
                    return hold("Recorded revision differs from the cleared plan.")
            if (strategy == UNCHANGED and
                    (not isinstance(history[i + 1], dict) or
                     history[i + 1].get("request_sha256") != event["request_sha256"])):
                return hold("The recorded retry does not match the rejected request.")
    if len(history) >= limit:
        return hold("Call limit reached. Preserve best candidate and unresolved issues.")
    if job.get("retry_authorized") is not True:
        return hold("The current scope does not authorize another submission.")
    if not cleared(history[-1], strategy):
        return result("PREPARE", strategy)
    return result("RETRY", strategy)


def cleared(event, strategy):
    plan = event.get("next")
    if not (isinstance(plan, dict) and plan.get("strategy") == strategy
            and plan.get("scope_preserved") is True
            and plan.get("preflight_passed") is True
            and plan.get("provider_compliant") is True):
        return False
    if strategy == REVISE:
        return (event.get("revision_permitted") is True
                and nonempty(plan.get("diagnosis")) and nonempty(plan.get("prompt"))
                and nonempty(plan.get("change")) and plan["change"].strip().lower() != "unchanged"
                and hex_id(event.get("request_sha256"), 64)
                and hex_id(plan.get("request_sha256"), 64)
                and event["request_sha256"] != plan["request_sha256"])
    if strategy == UNCHANGED:
        digest = event.get("request_sha256")
        return (event.get("confirmed_no_output") is True and hex_id(digest, 64)
                and plan.get("request_sha256") == digest
                and plan.get("change") in (None, "", "unchanged"))
    return (nonempty(plan.get("change"))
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
