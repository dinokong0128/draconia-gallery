#!/usr/bin/env python3
"""Validate declared style receipt evidence and disposition. Does not inspect images."""
import json
import re
import sys
from pathlib import Path

MAXIMA = {"face": 25, "contours": 20, "shading": 20, "hair": 15,
          "proportions": 10, "materials": 10}
PRESETS = {"watercolor-ink-anime@1.0", "cinematic-anime@1.0", "romantic-painterly-anime@1.0",
           "classical-fantasy@1.0", "romantic-fantasy-realism@1.0"}

def nonempty(value):
    return isinstance(value, str) and bool(value.strip())

def evidence(value):
    return nonempty(value) and value.strip().casefold().strip(" .!?") not in {
        "", "-", "?", "unknown", "uncertain", "unclear", "ambiguous", "unverified", "not checked",
        "not reviewed", "pending", "tbd", "n/a", "none", "pass", "ok", "checked", "true"}


def hex_id(value, length):
    return isinstance(value, str) and re.fullmatch(r"[a-fA-F0-9]{%d}" % length, value) is not None

def hand_result(receipt):
    """Check recorded observations, independent of the score and intended pose."""
    review = receipt.get("hand_qa")
    if (not isinstance(review, dict) or review.get("separate_pass") is not True
            or review.get("candidate_sha256") != receipt.get("candidate_sha256")
            or not evidence(review.get("scan"))):
        return "BLOCKED"
    figures = review.get("figures")
    count = review.get("figure_count")
    if type(count) is not int or not isinstance(figures, list) or count != len(figures):
        return "BLOCKED"
    statuses = [review.get("status")]
    seen = set()
    for figure in figures:
        if not isinstance(figure, dict) or not nonempty(figure.get("id")):
            return "BLOCKED"
        identity = figure["id"].strip().casefold()
        if identity in seen:
            return "BLOCKED"
        seen.add(identity)
        for side in ("left", "right"):
            item = figure.get(side)
            if not isinstance(item, dict):
                return "BLOCKED"
            statuses.append(item.get("status"))
            observed = item.get("observed")
            if observed == "HIDDEN":
                if (not evidence(item.get("reason")) or any(k in item for k in
                        ("orientation", "digits", "contact"))):
                    return "BLOCKED"
                continue
            if (observed not in ("LEFT", "RIGHT") or item.get("enlarged") is not True
                    or not all(evidence(item.get(k)) for k in
                               ("arm", "orientation", "digits", "contact"))):
                return "BLOCKED"
            if observed != side.upper():
                statuses.append("FAIL")
    if any(s not in ("PASS", "FAIL") for s in statuses):
        return "BLOCKED"
    return "FAIL" if "FAIL" in statuses else "PASS"


def validate(r):
    errors = []
    if not isinstance(r, dict):
        return ["Receipt must be a JSON object."]
    if r.get("policy_version") != "1.3.0":
        errors.append("Expected policy_version 1.3.0. For historical receipts use the validator from the recorded commit.")
    if not nonempty(r.get("preset")) or r["preset"] not in PRESETS:
        errors.append("Missing or unrecognized unchanged preset ID.")
    if r.get("mode") not in ("standalone", "pilot", "batch"):
        errors.append("Mode must be standalone, pilot, or batch.")
    for field in ("scope", "scene_id", "provider", "model", "prompt_revision",
                  "candidate_id", "reviewer", "primary_anchor", "next_action"):
        if not nonempty(r.get(field)):
            errors.append("Missing " + field + ". For unavailable model use 'unknown'.")
    if r.get("settings") is None:
        errors.append("Record actual settings or explicitly mark unknown.")
    if not hex_id(r.get("repository_commit"), 40):
        errors.append("Missing pinned repository commit.")
    if not hex_id(r.get("candidate_sha256"), 64):
        errors.append("Missing candidate SHA-256.")
    delivery = r.get("reference_delivery")
    delivery_ok = isinstance(delivery, dict) and delivery.get("all_required_delivered") is True and delivery.get("primary_anchor_standalone") is True and evidence(delivery.get("evidence"))
    comparisons = r.get("benchmark_comparisons")
    compared = isinstance(comparisons, list) and bool(comparisons) and all(isinstance(c, dict) and nonempty(c.get("reference")) and evidence(c.get("observation")) for c in comparisons)
    inspected = r.get("actual_image_inspected") is True
    lock_ok = r.get("mode") != "batch" or (nonempty(r.get("lock_revision")) and r.get("lock_compatible") is True)
    critical = r.get("critical_violations")
    if not isinstance(critical, list) or any(not nonempty(x) for x in critical):
        errors.append("Critical violations must be a list of concrete observations.")
        critical = []
    qa = r.get("independent_qa")
    if qa not in ("PASS", "FAIL", "NOT_REVIEWED"):
        errors.append("Independent QA must be PASS, FAIL or NOT_REVIEWED.")
    hands = hand_result(r)
    if hands == "FAIL" and qa != "FAIL":
        errors.append("Hand anatomy failed. Mark independent QA FAIL.")
    if hands == "BLOCKED" and qa == "PASS":
        errors.append("Hand review missing, stale or ambiguous. Reinspect this image.")
    dimensions = r.get("dimensions")
    scores = []
    if not isinstance(dimensions, dict) or set(dimensions) != set(MAXIMA):
        errors.append("Use exactly the six defined score dimensions.")
    else:
        for key, maximum in MAXIMA.items():
            d = dimensions[key]
            if not isinstance(d, dict) or d.get("max") != maximum:
                errors.append("Invalid dimension definition: " + key)
                continue
            score = d.get("score")
            if type(score) is int and 0 <= score <= maximum and evidence(d.get("observation")):
                scores.append(score)
            elif score is not None:
                errors.append("Invalid or unsupported score: " + key)
    complete = len(scores) == len(MAXIMA)
    evidence_ok = hands != "BLOCKED" and delivery_ok and compared and inspected and complete and qa != "NOT_REVIEWED"
    if complete:
        total = sum(scores)
        if type(r.get("total")) is not int or r["total"] != total:
            errors.append("Total must equal the six dimension scores.")
    else:
        total = None
        if r.get("total") is not None:
            errors.append("Do not assign a total to incomplete scoring.")
    if not evidence_ok:
        expected = "BLOCKED"
    elif critical or not lock_ok or qa == "FAIL" or total < 80:
        expected = "FAIL"
    elif total < 90:
        expected = "REVIEW"
    else:
        expected = "PASS"
    if r.get("disposition") != expected:
        errors.append("Disposition must be " + expected + " for the recorded evidence.")
    # A pass cannot coexist with missing/unverified evidence; no score can waive QA or lock.
    return errors

if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Usage: python3 validate_style_receipt.py RECEIPT.json")
    try:
        receipt = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        sys.exit(str(exc))
    problems = validate(receipt)
    if problems:
        print("\n".join(problems), file=sys.stderr)
        sys.exit(1)
    print("Receipt mechanically valid; visual fidelity and approval are not certified.")
