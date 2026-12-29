"""Check declared inputs before dispatch. Never authorizes or performs a call."""
import hashlib
import json
import re
import sys
from pathlib import Path

from retry_decision import MAX_CALLS, REVISE, decide
from validate_style_receipt import PRESETS, evidence, hex_id, nonempty, validate


# Flag for human review only. Never alter the request or infer safety from wording.
_NUMBER = (r"(?:\d{1,3}|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|"
           r"thirteen|fourteen|fifteen|sixteen|seventeen|eighteen|nineteen|"
           r"(?:twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety)"
           r"(?:[ -](?:one|two|three|four|five|six|seven|eight|nine))?)")
_AGE = re.compile(
    rf"\b(?:ages?|aged|age of)[: ]+{_NUMBER}\b|"
    rf"\b{_NUMBER}(?:\s*(?:-|to)\s*{_NUMBER})?[ -]*(?:years?[ -]+old|y/?o)\b|"
    r"\b\d{1,2}\s*-\s*\d{1,2}\b", re.I)


def check_inputs(record, ids):
    limit = record.get("attachment_limit")
    files = record.get("attachments")
    if type(limit) is not int or limit < 1 or not evidence(record.get("limit_source")):
        return "Verify current renderer capacity"
    if not isinstance(files, list) or not 1 <= len(files) <= limit:
        return "Check physical attachment count against renderer capacity"
    standalone = {r["id"] for r in record["references"] if r.get("standalone") is True}
    ordered = []
    for item in files:
        if not isinstance(item, dict) or not hex_id(item.get("sha256"), 64):
            return "Hash each outgoing file"
        members = item.get("ids")
        if not isinstance(members, list) or not members or not all(map(nonempty, members)):
            return "Map every outgoing file"
        if len(members) > 1 and (standalone.intersection(members)
                                 or not evidence(item.get("packing_evidence"))):
            return "Keep standalone inputs separate and verify board mapping"
        ordered.extend(members)
    if set(ordered) != ids or ordered != [r["id"] for r in record["references"]]:
        return "Reconcile outgoing attachment order and references"


def request_digest(record):
    keys = ("scope", "scene_id", "provider", "model", "settings", "prompt",
            "preset", "references", "attachments")
    return digest([record.get(k) for k in keys])


def digest(values):
    raw = json.dumps(values, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def review_digest(record):
    """Bind findings and limits to the exact dispatch without self-hashing."""
    review = dict(record.get("prompt_review", {}))
    review.pop("sha256", None)
    return digest([request_digest(record), record.get("repository_commit"),
                   record.get("required"), record.get("attachment_limit"),
                   record.get("limit_source"), review])


def check_prompt(record):
    prompt, review = record.get("prompt"), record.get("prompt_review")
    if not nonempty(prompt) or not isinstance(review, dict):
        return "Missing exact prompt or prompt review"
    if review.get("before_drafting") is not True or review.get("before_sending") is not True:
        return "Complete both prompt reviews"
    if (not all(evidence(review.get(k)) for k in ("draft_findings", "send_findings"))
            or review["draft_findings"].strip() == review["send_findings"].strip()):
        return "Record distinct findings for both prompt reviews"
    names = review.get("character_names")
    if not isinstance(names, list) or not all(map(nonempty, names)):
        return "Supply the applicable character names for review"
    if review.get("sha256") != review_digest(record):
        return "Recheck the exact prompt, preset and ordered references"
    folded = re.sub(r"[‐‑‒–—−]", "-", prompt)
    if _AGE.search(folded) and not evidence(review.get("age_review")):
        return "Review possible explicit age and record any necessary context or false positive"
    if any(re.search(r"(?<!\w)" + re.escape(n.strip()) + r"(?!\w)", prompt, re.I)
           for n in names) and not evidence(review.get("name_review")):
        return "Review character names in directions and verify any exact lettering"
    return None


def check(record):
    if not isinstance(record, dict):
        return "Missing preflight record"
    pin = record.get("repository_commit")
    manifest = Path(__file__).resolve().parents[1] / "package.json"
    meta = json.loads(manifest.read_text(encoding="utf-8")) if manifest.exists() else None
    if not hex_id(pin, 40) or (meta is not None and meta["repository_commit"] != pin):
        return "Check package revision"
    entry = manifest.with_name("SKILL.md")
    if meta is None and entry.is_file():
        text = entry.read_text(encoding="utf-8")
        if "ChatGPT edition" in text or "Package revision `" in text:
            revisions = re.findall(r"Package revision `([0-9a-f]{40})`", text)
            if revisions != [pin] or not text.startswith("---\nname: draconia-illustration\n"):
                return "Check installed ChatGPT revision"
        elif not (entry.parent / "references" / "review.md").is_file():
            return "Check installed ChatGPT revision"
    preset = record.get("preset")
    if not nonempty(preset) or preset not in PRESETS:
        return "Check preset"
    if meta is not None:
        name = meta["name"]
        if name not in ("draconia-illustration", "draconia-" + preset.split("@")[0]):
            return "Wrong style package"
    if (not all(nonempty(record.get(k)) for k in ("scope", "scene_id", "provider", "model"))
            or record.get("settings") is None):
        return "Check scope and provider details"
    if record.get("authorized") is not True or record.get("pending") is not False:
        return "Check current authorization and reconcile pending calls"
    if "remaining_shared" in record:
        left = record["remaining_shared"]
        if type(left) is not int or left <= 0:
            return "Check shared budget"
    job = record.get("job")
    if not isinstance(job, dict) or not isinstance(job.get("attempts"), list):
        return "Check ordered job history"
    limit = job.get("max_calls")
    if type(limit) is not int or not 1 <= limit <= MAX_CALLS or len(job["attempts"]) >= limit:
        return "Check attempt budget"
    if type(job.get("retry_authorized")) is not bool or (limit == 1 and job["retry_authorized"]):
        return "Check retry authorization"
    if job.get("safety_clearance", "trigger" not in job) is not True:
        return "Resolve the inherited provider decision before submission"
    if "remaining_shared" in job and (type(job["remaining_shared"]) is not int
                                      or job["remaining_shared"] <= 0
                                      or "remaining_shared" not in record):
        return "Check shared budget"
    if "trigger" in job:
        if (job.get("parent_assignment_id") != job.get("sender_id")
                or not nonempty(job.get("sender_id"))
                or job.get("safety_clearance") is not True
                or not hex_id(job.get("parent_history_sha256"), 64)
                or job.get("target_provider") != record.get("provider")):
            return "Check new-assignment lineage, safety clearance and target provider"
        trigger = job.get("trigger")
        if trigger in ("provider_switch", "provider_switch_and_user_correction"):
            if (not nonempty(job.get("source_provider"))
                    or job.get("source_provider") == job.get("target_provider")
                    or not evidence(job.get("handoff_reason"))):
                return "Check authorized provider-switch evidence"
        if trigger in ("user_correction", "provider_switch_and_user_correction"):
            if (not evidence(job.get("user_correction"))
                    or not nonempty(job.get("source_candidate_id"))
                    or not hex_id(job.get("source_candidate_sha256"), 64)):
                return "Check user correction and source candidate"
        if trigger not in ("provider_switch", "user_correction", "provider_switch_and_user_correction"):
            return "Unknown new-assignment trigger"
    if job["attempts"] and decide(job)["action"] != "RETRY":
        return "No retry clearance"
    for event in job["attempts"]:
        if event["outcome"] == "image":
            receipt = event["receipt"]
            if any(record.get(k) != receipt.get(k) for k in
                   ("scope", "scene_id", "provider", "repository_commit", "preset", "mode")):
                return "Check prior receipt scope"
    mode = record.get("mode")
    if mode not in ("batch", "standalone", "pilot"):
        return "Check mode"
    if mode == "batch":
        lock = record.get("lock")
        if not isinstance(lock, dict) or not nonempty(lock.get("revision")) or lock.get("compatible") is not True:
            return "Revalidate pilot lock"
        pilot = lock.get("pilot")
        if (validate(pilot) or pilot["mode"] != "pilot" or pilot["disposition"] != "PASS"
                or any(record.get(k) != pilot[k] for k in
                       ("scope", "provider", "model", "settings", "repository_commit", "preset"))):
            return "Check pilot receipt and conditioning"
    required = record.get("required")
    refs = record.get("references")
    if (not isinstance(required, list) or not required or not all(map(nonempty, required))
            or len(set(required)) != len(required) or not isinstance(refs, list)):
        return "Check required reference IDs"
    ids, primaries = set(), 0
    for ref in refs:
        if (not isinstance(ref, dict) or not nonempty(ref.get("id")) or ref["id"] in ids
                or not nonempty(ref.get("role")) or ref.get("verified") is not True
                or ref.get("deliverable") is not True):
            return "Check role, inspection and delivery"
        ids.add(ref["id"])
        if ref.get("primary") is True:
            if ref.get("standalone") is not True or ref["id"] not in required:
                return "Check standalone primary"
            primaries += 1
    if primaries != 1 or not set(required) <= ids:
        return "Missing required input or unique primary"
    reason = check_inputs(record, ids) or check_prompt(record)
    if reason:
        return reason
    if job["attempts"]:
        plan = job["attempts"][-1]["next"]
        if plan["strategy"] == REVISE and plan["prompt"] != record.get("prompt"):
            return "Debugged prompt does not match outgoing prompt"
    if job["attempts"] and job["attempts"][-1]["next"].get("request_sha256") != request_digest(record):
        return "Retry plan does not match the outgoing request"
    return None


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Usage: python3 -B check_preflight.py PRIVATE_PREFLIGHT.json")
    try:
        reason = check(json.loads(Path(sys.argv[1]).read_text(encoding="utf-8")))
    except (ValueError, KeyError, TypeError, OSError) as exc:
        sys.exit(str(exc))
    if reason:
        sys.exit("HOLD: " + reason)
    print("Declared checks passed. Verify live authority, visual inputs and delivery separately.")
