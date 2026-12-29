import sys
import unittest
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from check_receipt import check

NOW = datetime(2026, 1, 1, tzinfo=timezone.utc)


class ReceiptTests(unittest.TestCase):
    def setUp(self):
        self.a = dict(schema_version="1.0.0", assignment_id="fixture-assignment",
                      profile="pr-review", synthetic=True, target_ref="fixture-target",
                      revision="fixture-head", workspace_id="fixture-workspace",
                      channel_id="fixture-channel", thread_id="fixture-thread",
                      origin_binding="fixture-origin", recipient_id="fixture-reviewer",
                      terminal_reporter_id="fixture-coordinator", authorization_ref="fixture-authorization", scope_ref="fixture-scope",
                      expires_at="2026-01-02T00:00:00Z", max_rounds=3)
        self.r = {k: self.a[k] for k in ("schema_version", "assignment_id", "profile",
                                        "synthetic", "target_ref", "revision")}
        self.r.update(receipt_id="fixture-receipt", status="OWNER_ACCEPTANCE_REQUIRED",
                      verdict="PASS", evidence_ref="fixture-evidence", details="synthetic",
                      rounds_used=1, reviewed_head="fixture-head", ci_head="fixture-head", ci="success")
        self.o = {k: self.a[k] for k in ("workspace_id", "channel_id", "thread_id",
                                        "origin_binding", "target_ref", "synthetic")}
        self.o.update(actual_sender_id="fixture-coordinator", actual_reviewer_id="fixture-reviewer", authorization_verified=True,
                      policy_verified=True, receipt_verified=True, current_revision="fixture-head",
                      terminal_slot="unclaimed", rounds_used=1, blocking_findings_resolved=True,
                      independent_review_passed=True, reviewed_head="fixture-head",
                      ci_head="fixture-head", ci="success")

    def run_check(self, expected):
        self.assertEqual(check(self.a, self.r, self.o, NOW)["action"], expected)

    def test_pr_pass(self):
        self.run_check("READY")

    def test_missing_or_wrong_evidence(self):
        for key, bad in (("actual_sender_id", "wrong"), ("actual_reviewer_id", "wrong"), ("channel_id", "wrong"),
                         ("thread_id", "wrong"), ("origin_binding", "wrong"),
                         ("workspace_id", "wrong"), ("current_revision", "stale"),
                         ("authorization_verified", False), ("policy_verified", False),
                         ("receipt_verified", False), ("independent_review_passed", False),
                         ("blocking_findings_resolved", False), ("ci", "pending"),
                         ("ci_head", "stale"), ("reviewed_head", "stale"), ("synthetic", False)):
            with self.subTest(key=key):
                old = self.o[key]
                self.o[key] = bad
                self.run_check("HOLD")
                self.o[key] = old

    def test_wrong_receipt(self):
        for key, bad in (("assignment_id", "wrong"), ("target_ref", "wrong"),
                         ("revision", ""), ("verdict", "HOLD"), ("ci", "failure"),
                         ("reviewed_head", "stale"), ("synthetic", False),
                         ("receipt_id", " ")):
            with self.subTest(key=key):
                old = self.r[key]
                self.r[key] = bad
                self.run_check("HOLD")
                self.r[key] = old

    def test_nonterminal(self):
        self.r.update(status="CHANGES_REQUIRED", verdict="CHANGES_REQUIRED")
        self.o["actual_sender_id"] = "fixture-reviewer"
        self.run_check("WAIT")

    def test_recipient_cannot_impersonate_terminal_reporter(self):
        self.o["actual_sender_id"] = "fixture-reviewer"
        self.run_check("HOLD")

    def test_blocker(self):
        self.r.update(status="BLOCKED", verdict="HOLD")
        self.run_check("HOLD")
        self.o["blocker_verified"] = True
        self.run_check("READY")

    def test_slot(self):
        for state in ("reserved", "delivered", "uncertain", None):
            self.o["terminal_slot"] = state
            self.run_check("HOLD")

    def test_expiry(self):
        self.a["expires_at"] = "2025-12-31T00:00:00Z"
        self.run_check("HOLD")

    def test_round_limit(self):
        self.a["max_rounds"] = 0
        self.run_check("HOLD")
        self.a["max_rounds"] = 4
        self.run_check("HOLD")

    def art(self):
        digest = "a" * 64
        self.a.pop("max_rounds")
        for key in ("rounds_used", "reviewed_head", "ci_head", "ci"):
            self.r.pop(key)
        self.a.update(profile="illustration", revision=digest, max_calls=5,
                      predecessor_id="fixture-predecessor")
        self.r.update(profile="illustration", revision=digest, calls_used=5,
                      candidate_id="fixture-candidate", candidate_sha256=digest,
                      domain_action="READY_FOR_REVIEW")
        self.o.update(current_revision=digest, calls_used=5, candidate_id="fixture-candidate",
                      candidate_sha256=digest, domain_action="READY_FOR_REVIEW",
                      domain_validators_passed=True, shared_budget_verified=True)

    def test_art_fifth_call_pass(self):
        self.art()
        self.run_check("READY")

    def test_art_tighter_limit(self):
        self.art()
        self.a["max_calls"] = 4
        self.run_check("HOLD")

    def test_art_candidate_evidence(self):
        self.art()
        for key, bad in (("candidate_id", "wrong"), ("candidate_sha256", "b"*64),
                         ("domain_action", "RETRY"), ("domain_validators_passed", False),
                         ("shared_budget_verified", False), ("calls_used", 4)):
            with self.subTest(key=key):
                old = self.o[key]
                self.o[key] = bad
                self.run_check("HOLD")
                self.o[key] = old

    def test_unknown_fields_rejected(self):
        self.r["owner_approved"] = True
        self.run_check("HOLD")


if __name__ == "__main__":
    unittest.main()
