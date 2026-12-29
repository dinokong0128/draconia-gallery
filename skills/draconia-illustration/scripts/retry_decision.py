"""Choose the next action for one illustration. The calling agent owns rendering and QA."""
import hashlib
import json
import sys
from pathlib import Path

from validate_style_receipt import validate, nonempty, hex_id

GENERIC_ISSUES = {"", "other", "unknown", "unspecified", "moderation_blocked"}
UNCHANGED = "retry_unchanged"
REVISE = "debug_and_revise"
MAX_CALLS = 5  # One original plus up to four retries per assignment.


def _latest_candidate(job, candidate_id=None):
    """Return the latest generated candidate with a verifiable identity, if any."""
    history = job.get("attempts")
    if not isinstance(history, list):
        return None
    for event in reversed(history):
        if not isinstance(event, dict) or event.get("outcome") != "image":
            continue
        receipt = event.get("receipt")
        if (isinstance(receipt, dict) and nonempty(receipt.get("candidate_id"))
                and (candidate_id is None or receipt["candidate_id"] == candidate_id)
                and hex_id(receipt.get("candidate_sha256"), 64)):
            return receipt
    return None


def _unresolved_safety(job):
    """A new assignment must not be used to route around an active provider refusal."""
    history = job.get("attempts")
    if not isinstance(history, list):
        return True
    for index, event in enumerate(history):
        if not isinstance(event, dict) or event.get("outcome") != "safety":
            continue
        resolution = event.get("provider_resolution")
        if (isinstance(resolution, dict) and resolution.get("verified") is True
                and resolution.get("status") == "withdrawn_by_provider"
                and nonempty(event.get("id")) and resolution.get("attempt_id") == event["id"]
                and nonempty(resolution.get("evidence"))):
            continue
        if event.get("retry_permitted", True) is not True:
            return True
        if event.get("confirmed_no_output") is not True:
            return True
        issue = event.get("specific_issue")
        if issue is not None and not isinstance(issue, str):
            return True
        specific = (issue or "").strip().lower() not in GENERIC_ISSUES
        if specific and event.get("revision_permitted") is not True:
            return True
        if not any(isinstance(later, dict) and later.get("outcome") == "image"
                   for later in history[index + 1:]):
            return True
    return False


def _history_digest(job):
    raw = json.dumps(job.get("attempts", []), ensure_ascii=False,
                     sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def start_new_assignment(jobs, sender_id, assignment_id, *, authorized, trigger,
                         max_calls=MAX_CALLS, source_provider=None,
                         target_provider=None, reason=None, correction=None,
                         candidate_assignment_id=None, candidate_id=None):
    """Create a linked, auditable fresh budget. Repeated IDs never reset existing work."""
    if authorized is not True or not isinstance(jobs, dict):
        raise ValueError("Check author authorization and scene record")
    if not (nonempty(sender_id) and nonempty(assignment_id)
            and sender_id in jobs and sender_id != assignment_id):
        raise ValueError("Check predecessor and new assignment IDs")
    if type(max_calls) is not int or not 1 <= max_calls <= MAX_CALLS:
        raise ValueError("Check author limit (one through five total calls)")
    sender = jobs[sender_id]
    if not isinstance(sender, dict) or not isinstance(sender.get("attempts"), list):
        raise ValueError("Reconcile predecessor attempt history")
    allowed = ("provider_switch", "user_correction", "provider_switch_and_user_correction")
    if trigger not in allowed:
        raise ValueError("A fresh assignment requires an authorized provider switch or user correction")

    origin = sender_id if candidate_assignment_id is None else candidate_assignment_id
    if not nonempty(origin) or not isinstance(jobs.get(origin), dict):
        raise ValueError("Unknown candidate assignment")
    if origin != sender_id and not nonempty(candidate_id):
        raise ValueError("Identify the exact source candidate")
    candidate = _latest_candidate(jobs[origin], candidate_id)
    if candidate_id is not None and candidate is None:
        raise ValueError("Unknown source candidate")
    pending = any(jobs[key].get("safety_clearance", "trigger" not in jobs[key]) is not True
                  or _unresolved_safety(jobs[key]) for key in (sender_id, origin))
    is_provider_switch = trigger in ("provider_switch", "provider_switch_and_user_correction")
    is_user_correction = trigger in ("user_correction", "provider_switch_and_user_correction")

    current_provider = sender.get("target_provider") or sender.get("provider")
    if current_provider and source_provider and current_provider != source_provider:
        raise ValueError("Check the active provider")
    if is_provider_switch and (not nonempty(source_provider) or not nonempty(target_provider)
            or source_provider == target_provider or not nonempty(reason)):
        raise ValueError("Record distinct source and target providers and the authorized handoff reason")

    if is_user_correction:
        if not nonempty(correction) or candidate is None:
            raise ValueError("A user correction needs explicit correction text and an existing generated candidate")
        observed_provider = candidate.get("provider")
        if source_provider is None:
            source_provider = sender.get("target_provider") if origin != sender_id else observed_provider
            if origin != sender_id and not source_provider:
                source_provider = sender.get("provider") or observed_provider
        if origin == sender_id and observed_provider and source_provider and observed_provider != source_provider:
            raise ValueError("Source provider does not match the selected candidate")
        if target_provider is None:
            target_provider = source_provider
        if not nonempty(target_provider):
            raise ValueError("Record the provider for the corrected assignment")
        if trigger == "user_correction" and target_provider != source_provider:
            raise ValueError("A provider change with a user correction requires the combined authorized trigger")

    identity = dict(sender_id=sender_id, parent_assignment_id=sender_id,
                    trigger=trigger, max_calls=max_calls,
                    source_provider=source_provider, target_provider=target_provider,
                    handoff_reason=reason if is_provider_switch else None,
                    user_correction=correction if is_user_correction else None,
                    source_candidate_id=candidate.get("candidate_id") if candidate else None,
                    source_candidate_sha256=candidate.get("candidate_sha256") if candidate else None,
                    candidate_assignment_id=origin,
                    parent_history_sha256=_history_digest(sender))

    # Idempotency is checked before re-evaluating the predecessor's now-changing history.
    # Reusing an ID never resets the receiver; a different source candidate is a conflict.
    if assignment_id in jobs:
        existing = jobs[assignment_id]
        stable_identity = {k: v for k, v in identity.items() if k != "parent_history_sha256"}
        if not isinstance(existing, dict) or any(existing.get(k, sender_id if k == "candidate_assignment_id" else None) != v for k, v in stable_identity.items()):
            raise ValueError("Reconcile conflicting reuse of an assignment ID")
        if pending:
            existing["safety_clearance"] = False
        elif existing.get("safety_clearance") is False and not existing.get("attempts"):
            existing["safety_clearance"] = True
            existing["rechecked_history_sha256"] = _history_digest(sender)
        return existing

    job = dict(identity, safety_clearance=not pending, attempts=[], retry_authorized=max_calls > 1)
    # Carry references to any explicit shared budget; never replenish it on a new task.
    for key in ("shared_budget_id", "shared_budget_limit", "shared_budget_spent",
                "remaining_shared", "shared_limit"):
        if key in sender:
            job[key] = sender[key]
    jobs[assignment_id] = job
    return job


def handoff_job(jobs, sender_id, assignment_id, *, authorized,
                source_provider, target_provider, reason, max_calls=MAX_CALLS):
    """Create a fresh per-image assignment for an authorized provider switch."""
    return start_new_assignment(
        jobs, sender_id, assignment_id, authorized=authorized,
        trigger="provider_switch", max_calls=max_calls,
        source_provider=source_provider, target_provider=target_provider,
        reason=reason)


def correction_job(jobs, sender_id, assignment_id, *, authorized,
                   correction, target_provider=None, max_calls=MAX_CALLS,
                   candidate_assignment_id=None, candidate_id=None):
    """Create a fresh per-image assignment from an explicit user correction."""
    return start_new_assignment(
        jobs, sender_id, assignment_id, authorized=authorized,
        trigger="user_correction", max_calls=max_calls,
        target_provider=target_provider, correction=correction,
        candidate_assignment_id=candidate_assignment_id, candidate_id=candidate_id)


def combined_correction_handoff_job(jobs, sender_id, assignment_id, *, authorized,
                                    correction, source_provider, target_provider,
                                    reason, max_calls=MAX_CALLS,
                                    candidate_assignment_id=None, candidate_id=None):
    """Create one fresh assignment when a user correction and provider switch coincide."""
    return start_new_assignment(
        jobs, sender_id, assignment_id, authorized=authorized,
        trigger="provider_switch_and_user_correction", max_calls=max_calls,
        source_provider=source_provider, target_provider=target_provider,
        reason=reason, correction=correction,
        candidate_assignment_id=candidate_assignment_id, candidate_id=candidate_id)


def decide(job):
    """Use the current assignment’s complete private attempt history. Only RETRY permits another call."""
    def result(action, reason):
        return {"action": action, "reason": reason}

    def hold(reason):
        return result("HOLD", reason)

    if not isinstance(job, dict):
        return hold("Expected an illustration record.")
    if job.get("safety_clearance", "trigger" not in job) is not True:
        return hold("Resolve the inherited provider decision before submission.")
    history = job.get("attempts")
    if not isinstance(history, list) or not history:
        return hold("Record the original submission first.")
    limit = job.get("max_calls", MAX_CALLS)
    if type(limit) is not int or not 1 <= limit <= MAX_CALLS:
        return hold("Use the authorized call limit, between one and five.")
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
