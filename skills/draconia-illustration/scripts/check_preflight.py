"""Check declared inputs before dispatch. Never authorizes or performs a call."""
import json
import sys
from pathlib import Path

from retry_decision import decide
from validate_style_receipt import PRESETS, hex_id, nonempty, validate


def check(record):
    if not isinstance(record, dict):
        return "Missing preflight record"
    pin = record.get("repository_commit")
    manifest = Path(__file__).resolve().parents[1] / "package.json"
    meta = json.loads(manifest.read_text(encoding="utf-8")) if manifest.exists() else None
    if not hex_id(pin, 40) or (meta is not None and meta["repository_commit"] != pin):
        return "Check package revision"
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
    if type(limit) is not int or not 1 <= limit <= 4 or len(job["attempts"]) >= limit:
        return "Check attempt budget"
    if type(job.get("retry_authorized")) is not bool or (limit == 1 and job["retry_authorized"]):
        return "Check retry authorization"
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
