import unittest
from retry_decision import MAX_CALLS, combined_correction_handoff_job, correction_job, decide, handoff_job
from test_validate_style_receipt import receipt


def image(n, points=85):
    r = receipt()
    r["dimensions"]["face"]["score"] -= 100 - points
    r["total"] = points
    r["disposition"] = "PASS" if points >= 90 else "REVIEW" if points >= 80 else "FAIL"
    return dict(id=str(n), outcome="image", receipt=r)


def check(*events, **options):
    job = dict(attempts=list(events), retry_authorized=True)
    return decide({**job, **options})


def prepare(*events):
    decision = check(*events)
    assert decision["action"] == "PREPARE", decision
    events[-1]["next"] = dict(strategy=decision["reason"], change="documented correction",
                              preflight_passed=True, scope_preserved=True,
                              provider_compliant=True, issue_resolved=True)


def rejected(n=1, **fields):
    event = dict(id=str(n), outcome="safety", stage="output", specific_issue="other",
                 revision_permitted=False, confirmed_no_output=True, request_sha256="a"*64)
    event.update(fields)
    return event


def unchanged(*events):
    prepare(*events)
    plan = events[-1]["next"]
    plan.pop("issue_resolved")
    plan.pop("change")
    plan["request_sha256"] = events[-1]["request_sha256"]


class TestRecovery(unittest.TestCase):
    def test_borderline(self):
        a = image(1, 80)
        self.assertEqual(check(a)["reason"], "targeted_correction")
        prepare(a)
        self.assertEqual(check(a)["action"], "RETRY")
        self.assertEqual(check(a, image(2, 90))["action"], "READY_FOR_REVIEW")

    def test_critical_overrides_total(self):
        a = image(1, 100)
        a["receipt"].update(critical_violations=["wrong medium"], disposition="FAIL")
        self.assertEqual(check(a)["reason"], "recheck_references_and_regenerate")

    def test_fail_and_budget(self):
        attempts = []
        for n in range(1, 4):
            attempts.append(image(n, 77))
            prepare(*attempts)
            self.assertEqual(check(*attempts)["action"], "RETRY")
        self.assertEqual(check(*attempts)["reason"], "fresh_generation")
        fourth = image(4)
        self.assertEqual(check(*attempts, fourth)["action"], "PREPARE")
        prepare(*attempts, fourth)
        self.assertEqual(check(*attempts, fourth, image(5))["action"], "HOLD")
        self.assertEqual(check(*attempts, fourth, image(5, 93))["action"], "READY_FOR_REVIEW")

    def test_authorization(self):
        self.assertEqual(check(image(1), retry_authorized=False)["action"], "HOLD")
        self.assertEqual(check(image(1), max_calls=1)["action"], "HOLD")

    def test_unspecified_retries_once_without_a_correction(self):
        for issue in (None, "", " OTHER ", "unknown", "unspecified", "moderation_blocked"):
            with self.subTest(issue=issue):
                a = rejected(specific_issue=issue)
                self.assertEqual(check(a), dict(action="PREPARE", reason="retry_unchanged"))
                unchanged(a)
                self.assertEqual(check(a), dict(action="RETRY", reason="retry_unchanged"))
                b = dict(image(2, 96), request_sha256=a["request_sha256"])
                self.assertEqual(check(a, b)["action"], "READY_FOR_REVIEW")
                self.assertEqual(check(a, rejected(2))["action"], "HOLD")

    def test_debug_remaining_budget(self):
        a = rejected(prompt="old prompt")
        unchanged(a)
        b = rejected(2, prompt=a["prompt"], revision_permitted=True)
        self.assertEqual(check(a, b)["reason"], "debug_and_revise")
        prepare(a, b)
        self.assertEqual(check(a, b)["action"], "PREPARE")
        b["next"].update(prompt="old   prompt", diagnosis="conflicting positions",
                         request_sha256="b"*64)
        self.assertEqual(check(a, b)["action"], "HOLD")
        b["next"]["prompt"] = "new blocking"
        self.assertEqual(check(a, b)["action"], "RETRY")
        c = rejected(3, prompt="new blocking", request_sha256="b"*64, revision_permitted=True)
        self.assertEqual(check(a, b, dict(c, prompt="different"))["action"], "HOLD")
        prepare(a, b, c)
        c["next"].update(prompt=a["prompt"], diagnosis="unclear framing", request_sha256="c"*64)
        self.assertEqual(check(a, b, c)["action"], "HOLD")
        c["next"]["prompt"] = "wider angle"
        self.assertEqual(check(a, b, c)["action"], "RETRY")
        d = rejected(4, prompt="wider angle", request_sha256="c"*64, revision_permitted=True)
        self.assertEqual(check(a, b, c, d)["action"], "PREPARE")
        prepare(a, b, c, d)
        d["next"].update(prompt="newest distinct prompt", diagnosis="reframed conflicting action", request_sha256="d"*64)
        self.assertEqual(check(a, b, c, d)["action"], "RETRY")
        fifth = rejected(5, prompt="newest distinct prompt", request_sha256="d"*64, revision_permitted=True)
        self.assertEqual(check(a, b, c, d, fifth)["action"], "HOLD")

    def test_no_output_requires_confirmation(self):
        a = rejected()
        del a["confirmed_no_output"]
        self.assertEqual(check(a)["action"], "HOLD")
        self.assertEqual(check(rejected(confirmed_no_output=False))["action"], "HOLD")
        self.assertEqual(check(rejected(retry_permitted=False))["action"], "HOLD")
        self.assertEqual(check(rejected(specific_issue=["other", "specific"]))["action"], "HOLD")
        self.assertEqual(check(rejected(outcome="unknown"))["action"], "HOLD")

    def test_unchanged_needs_matching_request_and_preflight(self):
        a = rejected()
        unchanged(a)
        for field in ("provider_compliant", "scope_preserved", "preflight_passed"):
            bad = dict(a, next={**a["next"], field: False})
            self.assertEqual(check(bad)["action"], "PREPARE")
        for bad in ({"change": "rewrite"}, {"request_sha256": "b"*64},
                    {"strategy": "repair_request"}):
            self.assertEqual(check(dict(a, next={**a["next"], **bad}))["action"], "PREPARE")
        for digest in (None, "", "x"*64):
            self.assertEqual(check(dict(a, request_sha256=digest,
                                        next=dict(a["next"], request_sha256=digest)))["action"],
                             "PREPARE")
        self.assertEqual(check(a, image(2, 95))["action"], "HOLD")
        self.assertEqual(check(a, dict(image(2, 95), request_sha256="c"*64))["action"], "HOLD")

    def test_shared_limit_and_authorization(self):
        a = dict(id="1", outcome="invalid_request", confirmed_no_output=True,
                 specific_issue="attachment count")
        prepare(a)
        b = rejected(2)
        unchanged(a, b)
        self.assertEqual(check(a, b, retry_authorized=False)["action"], "HOLD")
        self.assertEqual(check(a, b, max_calls=2)["action"], "HOLD")
        self.assertEqual(check(a, b, max_calls=3)["action"], "RETRY")
        c = dict(image(3, 83), request_sha256=b["request_sha256"])
        self.assertEqual(check(a, b, c, max_calls=3)["action"], "HOLD")
        prepare(a, b, c)
        self.assertEqual(check(a, b, c)["reason"], "targeted_correction")
        self.assertEqual(check(a, b, c, image(4, 95))["action"], "READY_FOR_REVIEW")
        self.assertEqual(check(a, b, c, rejected(4))["action"], "HOLD")

    def test_one_refusal_budget_across_both_paths(self):
        a = rejected()
        unchanged(a)
        b = rejected(2, specific_issue="specific documented problem", revision_permitted=True)
        self.assertEqual(check(a, b)["action"], "HOLD")
        prepare(b)
        self.assertEqual(check(b, a)["action"], "HOLD")

    def test_explicit_correction(self):
        a = dict(id="1", outcome="safety", specific_issue="specific documented problem")
        self.assertEqual(check(a)["action"], "HOLD")
        a["revision_permitted"] = True
        prepare(a)
        self.assertEqual(check(a)["action"], "RETRY")
        self.assertEqual(check(a, dict(a, id="2"))["action"], "HOLD")
        for field in ("scope_preserved", "issue_resolved", "provider_compliant", "preflight_passed"):
            a["next"][field] = False
            self.assertEqual(check(a)["action"], "PREPARE")
            a["next"][field] = True

    def test_transport_and_invalid_input(self):
        a = dict(id="1", outcome="transient")
        self.assertEqual(check(a)["action"], "HOLD")
        a["confirmed_no_output"] = True
        prepare(a)
        self.assertEqual(check(a)["action"], "RETRY")
        b = dict(id="2", outcome="invalid_request", confirmed_no_output=True,
                 specific_issue="invalid aspect ratio parameter")
        self.assertEqual(check(a, b)["reason"], "repair_request")
        self.assertEqual(check(a, b, max_calls=2)["action"], "HOLD")

    def test_evidence_and_lock(self):
        a = image(1, 98)
        a["receipt"].update(actual_image_inspected=False, disposition="BLOCKED")
        self.assertEqual(check(a)["action"], "HOLD")
        a["receipt"].update(actual_image_inspected=True, mode="batch", disposition="FAIL")
        self.assertEqual(check(a)["action"], "HOLD")

    def test_corrupt_history(self):
        a = image(1)
        self.assertEqual(check(a, image(2))["action"], "HOLD")
        prepare(a)
        self.assertEqual(check(a, a)["action"], "HOLD")
        b = image(2)
        b["receipt"]["provider"] = "different"
        self.assertEqual(check(a, b)["action"], "HOLD")
        self.assertEqual(check(dict(id="1", outcome="image"))["action"], "HOLD")
        self.assertEqual(check(dict(id="1", outcome="unknown"))["action"], "HOLD")


    def test_five_total_calls(self):
        self.assertEqual(MAX_CALLS, 5)
        events = []
        for n in range(1, 5):
            event = dict(id=str(n), outcome="transient", confirmed_no_output=True)
            event["next"] = dict(strategy="retry_after_backoff", change="provider backoff observed",
                                 preflight_passed=True, scope_preserved=True,
                                 provider_compliant=True)
            events.append(event)
        self.assertEqual(check(*events, max_calls=5)["action"], "RETRY")
        fifth = dict(id="5", outcome="transient", confirmed_no_output=True)
        self.assertEqual(check(*events, fifth, max_calls=5)["action"], "HOLD")
        self.assertEqual(check(*events, max_calls=4)["action"], "HOLD")

    def test_provider_switch_starts_fresh_assignment(self):
        candidate = image(1, 95)
        candidate["receipt"]["provider"] = "ChatGPT"
        sender = dict(attempts=[candidate], shared_budget_id="shared-1",
                      shared_budget_limit=12, shared_budget_spent=7, remaining_shared=5)
        jobs = {"chatgpt-a": sender}
        new = handoff_job(jobs, "chatgpt-a", "grok-b", authorized=True,
                          source_provider="ChatGPT", target_provider="Grok",
                          reason="Author-authorized provider handoff")
        self.assertEqual(new["attempts"], [])
        self.assertEqual(new["max_calls"], 5)
        self.assertEqual(new["trigger"], "provider_switch")
        self.assertEqual(new["parent_assignment_id"], "chatgpt-a")
        self.assertEqual(new["source_candidate_sha256"], candidate["receipt"]["candidate_sha256"])
        self.assertEqual(new["remaining_shared"], 5)
        new["attempts"].append(dict(id="g1", outcome="transient", confirmed_no_output=True))
        duplicate = handoff_job(jobs, "chatgpt-a", "grok-b", authorized=True,
                                source_provider="ChatGPT", target_provider="Grok",
                                reason="Author-authorized provider handoff")
        self.assertIs(duplicate, new)
        self.assertEqual(len(duplicate["attempts"]), 1)
        self.assertEqual(len(sender["attempts"]), 1)
        sender["attempts"].append(dict(id="later", outcome="transient", confirmed_no_output=True))
        self.assertIs(handoff_job(jobs, "chatgpt-a", "grok-b", authorized=True,
                                  source_provider="ChatGPT", target_provider="Grok",
                                  reason="Author-authorized provider handoff"), new)

    def test_provider_switch_cannot_bypass_safety_refusal(self):
        sender = dict(attempts=[dict(id="r1", outcome="safety", specific_issue="other",
                                     confirmed_no_output=True, retry_permitted=True)])
        new = handoff_job({"a": sender}, "a", "b", authorized=True,
                          source_provider="ChatGPT", target_provider="Grok",
                          reason="Authorized transfer request")
        self.assertFalse(new["safety_clearance"])
        self.assertEqual(decide(new)["action"], "HOLD")

    def test_user_correction_starts_fresh_assignment(self):
        candidate = image(1, 90)
        candidate["receipt"]["provider"] = "ChatGPT"
        sender = dict(attempts=[candidate], remaining_shared=3, shared_budget_id="shared-2")
        jobs = {"original": sender}
        new = correction_job(jobs, "original", "corrected", authorized=True,
                             correction="Correct the left hand and regenerate.",
                             target_provider="ChatGPT")
        self.assertEqual(new["attempts"], [])
        self.assertEqual(new["max_calls"], 5)
        self.assertEqual(new["trigger"], "user_correction")
        self.assertEqual(new["user_correction"], "Correct the left hand and regenerate.")
        self.assertEqual(new["source_candidate_id"], candidate["receipt"]["candidate_id"])
        self.assertEqual(new["source_candidate_sha256"], candidate["receipt"]["candidate_sha256"])
        self.assertEqual(new["remaining_shared"], 3)
        new["attempts"].append(dict(id="c1", outcome="transient", confirmed_no_output=True))
        duplicate = correction_job(jobs, "original", "corrected", authorized=True,
                                   correction="Correct the left hand and regenerate.",
                                   target_provider="ChatGPT")
        self.assertIs(duplicate, new)
        self.assertEqual(len(duplicate["attempts"]), 1)

    def test_user_correction_requires_existing_candidate_and_text(self):
        with self.assertRaises(ValueError):
            correction_job({"a": {"attempts": []}}, "a", "b", authorized=True,
                           correction="Fix the face", target_provider="ChatGPT")
        candidate = image(1, 90)
        jobs = {"a": {"attempts": [candidate]}}
        with self.assertRaises(ValueError):
            correction_job(jobs, "a", "provider-change", authorized=True,
                           correction="Fix the face", target_provider="Grok")
        with self.assertRaises(ValueError):
            correction_job(jobs, "a", "b", authorized=True,
                           correction=" ", target_provider="ChatGPT")


    def test_combined_user_correction_and_provider_switch_is_one_assignment(self):
        candidate = image(1, 90)
        candidate["receipt"]["provider"] = "ChatGPT"
        jobs = {"original": dict(attempts=[candidate])}
        new = combined_correction_handoff_job(
            jobs, "original", "combined", authorized=True,
            correction="Correct the cuff and regenerate.",
            source_provider="ChatGPT", target_provider="Grok",
            reason="Author-authorized provider switch with requested correction")
        self.assertEqual(new["trigger"], "provider_switch_and_user_correction")
        self.assertEqual(new["max_calls"], 5)
        self.assertEqual(new["attempts"], [])
        self.assertEqual(new["source_candidate_sha256"], candidate["receipt"]["candidate_sha256"])


    def test_two_returned_poster_edits_preserve_sources_and_budgets(self):
        """An agent assignment and permission to submit are separate decisions.

        Operator check before rendering: assign both existing edits once in
        one thread, retaining each source and correction. An unverified agent
        name cannot identify a renderer. Report submission status separately
        from assignment delivery. Never infer a withdrawal from a handoff.
        """
        jobs = {}
        for key, digit in (("a", "1"), ("b", "2")):
            with self.subTest(poster=key):
                origin, sender, receiver = key + "-source", key + "-edit", key + "-transfer"
                candidate = image(1, 90)
                candidate["receipt"].update(provider="original", candidate_id=key,
                                            candidate_sha256=digit * 64)
                jobs[origin] = dict(attempts=[candidate])
                history = [dict(id="1", outcome="invalid_request", confirmed_no_output=True,
                                specific_issue="attachment limit"), rejected(2), rejected(3)]
                jobs[sender] = dict(provider="editor", attempts=history, remaining_shared=2)

                # Reproduce the preliminary switch-only record in isolation.
                bare = handoff_job(dict(jobs), sender, receiver, authorized=True,
                                   source_provider="editor", target_provider="agent",
                                   reason="Assign edit")
                self.assertEqual(decide(bare)["action"], "HOLD")
                self.assertIsNone(bare["source_candidate_id"])
                self.assertIsNone(bare["user_correction"])

                # With a known renderer, link the exact external candidate AND
                # the failed edit history. A new budget is not provider clearance.
                options = dict(authorized=True, correction="Match composition " + key,
                               source_provider="editor", target_provider="renderer",
                               reason="Authorized correction and transfer",
                               candidate_assignment_id=origin, candidate_id=key)

                def assign(**changes):
                    return combined_correction_handoff_job(
                        jobs, sender, receiver, **dict(options, **changes))

                with self.assertRaises(ValueError):
                    assign(candidate_id="wrong-image")
                job = assign()
                self.assertEqual(job["source_candidate_id"], key)
                self.assertEqual(job["source_candidate_sha256"], digit * 64)
                self.assertEqual(job["candidate_assignment_id"], origin)
                self.assertEqual(job["user_correction"], options["correction"])
                self.assertEqual(job["parent_assignment_id"], sender)
                self.assertEqual((job["attempts"], job["max_calls"]), ([], 5))
                self.assertEqual(job["remaining_shared"], 2)
                self.assertIs(assign(), job)
                self.assertFalse(job["safety_clearance"])
                self.assertEqual(decide(job)["action"], "HOLD")
                self.assertIn("before submission", decide(job)["reason"])
                # Synthetic control only. Both refusals need independent evidence.
                for event in history[1:]:
                    event["provider_resolution"] = dict(
                        verified=True, status="withdrawn_by_provider",
                        attempt_id=event["id"], evidence="synthetic receipt " + event["id"])
                    self.assertIs(assign(), job)
                    self.assertEqual(job["safety_clearance"], event is history[-1])
                self.assertEqual(len(jobs[sender]["attempts"]), 3)
                job["attempts"].append(dict(id="4", outcome="transient", confirmed_no_output=True))
                self.assertIs(assign(), job)
                self.assertEqual(len(job["attempts"]), 1)
        self.assertEqual(len(jobs), 6)
        self.assertIsNot(jobs["a-transfer"]["attempts"], jobs["b-transfer"]["attempts"])

if __name__ == "__main__":
    unittest.main()
