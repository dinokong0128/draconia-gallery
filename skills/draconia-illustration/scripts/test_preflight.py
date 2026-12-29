import unittest
from check_preflight import check, review_digest, request_digest
from test_validate_style_receipt import receipt


class TestPreflight(unittest.TestCase):
    def setUp(self):
        pilot = receipt()
        self.record = {k: pilot[k] for k in ("scope", "scene_id", "provider", "model",
                                             "settings", "repository_commit", "preset")}
        self.record.update(mode="batch", authorized=True, pending=False,
                           job=dict(max_calls=1, retry_authorized=False, attempts=[]),
                           lock=dict(revision="a", compatible=True, pilot=pilot),
                           attachment_limit=5, limit_source="renderer settings",
                 attachments=[dict(ids=["A"], sha256="e"*64)],
                 required=["A"], references=[dict(id="A", role="anchor", primary=True,
                               standalone=True, verified=True, deliverable=True)])

        self.record["prompt_review"] = dict(before_drafting=True, before_sending=True,
                 draft_findings="Verify window position", send_findings="Window at left, no lettering",
                                            character_names=["Rowan"])
        self.compose("Two friends look out of the window.")

    def compose(self, text):
        self.record["prompt"] = text
        self.record["prompt_review"]["sha256"] = review_digest(self.record)

    def test_age_forms_and_context(self):
        for form in ("sixteen-year-old", "16 year old", "14–15", "aged fifteen",
                     "age: 16", "sixteen‑year‑old", "16yo", "fourteen to fifteen years old"):
            self.compose("Two school friends, " + form + ".")
            self.assertIn("age", check(self.record), form)
        self.record["prompt_review"]["age_review"] = "Required context verified against brief"
        self.compose(self.record["prompt"])
        self.assertIsNone(check(self.record))

    def test_name_and_lettering(self):
        self.compose("Show ROWAN in the doorway.")
        self.assertIn("names", check(self.record))
        self.compose('Letter exactly “Rowan!”')
        self.record["prompt_review"]["name_review"] = "Verbatim approved lettering"
        self.compose(self.record["prompt"])
        self.assertIsNone(check(self.record))

    def test_every_mode_and_changed_request(self):
        self.compose("December 1996. Two friends, 16:9, twelve guests.")
        for mode in ("batch", "standalone", "pilot"):
            r = dict(self.record, mode=mode)
            self.assertIsNone(check(r))
            for key in ("before_drafting", "before_sending"):
                bad = dict(r, prompt_review=dict(r["prompt_review"], **{key: False}))
                self.assertIsNotNone(check(bad))
            for bad in (dict(r, prompt="Revised"), dict(r, prompt_review=None),
                        dict(r, references=r["references"]+[dict(id="B", role="prop",
                             verified=True, deliverable=True)])):
                self.assertIsNotNone(check(bad))

    def test_handoff(self):
        from retry_decision import handoff_job, decide
        sender = self.record["job"]
        sender["attempts"].append(dict(id="old", outcome="transient"))
        jobs = {"A": sender}
        self.assertEqual(decide(sender)["action"], "HOLD")
        job = handoff_job(jobs, "A", "B", authorized=True, source_provider="example", target_provider="Grok", reason="author-approved handoff")
        self.record["job"] = job
        self.record["provider"] = "Grok"
        self.record["mode"] = "standalone"
        self.record["prompt_review"]["sha256"] = review_digest(self.record)
        self.assertIsNone(check(self.record))
        self.assertEqual((job["attempts"], job["max_calls"]), ([], 5))
        job["attempts"].append(dict(id="new", outcome="transient", confirmed_no_output=True))
        self.assertEqual(decide(job)["action"], "PREPARE")
        self.assertIs(job, handoff_job(jobs, "A", "B", authorized=True, source_provider="example", target_provider="Grok", reason="author-approved handoff"))
        self.assertEqual(len(job["attempts"]), 1)
        self.assertEqual(sender["attempts"][0]["id"], "old")
        self.assertFalse(handoff_job(jobs, "B", "C", authorized=True, max_calls=1, source_provider="Grok", target_provider="Claude", reason="author-approved handoff")["retry_authorized"])
        for target, auth in [("A", True), ("D", False), ("C", True)]:
            with self.assertRaises(ValueError):
                handoff_job(jobs, "A", target, authorized=auth, source_provider="example", target_provider="Claude", reason="author-approved handoff")

    def test_single_attempt_allowed(self):
        self.assertIsNone(check(self.record))
        self.record["job"]["attempts"].append({"id": "used", "outcome": "transient"})
        self.assertIsNotNone(check(self.record))

    def test_pending_or_budget(self):
        for override in (dict(pending=True), dict(remaining_shared=0),
                         dict(remaining_shared=True), dict(authorized=False)):
            self.assertIsNotNone(check(dict(self.record, **override)))

    def test_lock(self):
        for override in (dict(lock=None), dict(settings={"changed": True}),
                         dict(preset="classical-fantasy@1.0"), dict(scope="other")):
            self.assertIsNotNone(check(dict(self.record, **override)))
        self.record["lock"]["pilot"]["independent_qa"] = "FAIL"
        self.assertIsNotNone(check(self.record))

    def test_input_roles(self):
        self.assertIsNotNone(check(dict(self.record, required=["A", "B"])))
        for field in ("verified", "deliverable", "standalone", "primary"):
            self.assertIsNotNone(check(dict(self.record, references=[
                dict(self.record["references"][0], **{field: False})])))

    def test_uncleared_retry(self):
        job = dict(max_calls=4, retry_authorized=True, attempts=[
            dict(id="t1", outcome="transient", confirmed_no_output=True)])
        self.assertIsNotNone(check(dict(self.record, job=job)))
        job["attempts"][0]["next"] = dict(strategy="retry_after_backoff",
            preflight_passed=True, provider_compliant=True, scope_preserved=True, change="waited",
            request_sha256=request_digest(self.record))
        self.assertIsNone(check(dict(self.record, job=job)))

    def test_physical_capacity_and_packing(self):
        r = self.record
        for i in range(5):
            key = str(i)
            r["references"].append(dict(id=key, role="prop", verified=True, deliverable=True))
            r["attachments"].append(dict(ids=[key], sha256=key*64))
        self.compose(r["prompt"])
        self.assertIn("count", check(r))
        last = r["attachments"].pop()
        board = r["attachments"][-1]
        board["ids"].extend(last["ids"])
        self.assertIn("mapping", check(r))
        board.update(packing_evidence="Source hashes compared against panels 1 and 2", sha256="d"*64)
        self.compose(r["prompt"])
        self.assertIsNone(check(r))
        board["sha256"] = "a"*64
        self.assertIsNotNone(check(r))
        board["ids"].reverse()
        self.compose(r["prompt"])
        self.assertIn("order", check(r))
        board["ids"].reverse()
        r["attachments"][0]["ids"].append("0")
        self.assertIn("standalone", check(r))

    def test_checkboxes_are_insufficient(self):
        r = self.record
        for value in (None, "unknown", "PASS", "  ", "checked", r["prompt_review"]["draft_findings"]):
            r["prompt_review"]["send_findings"] = value
            self.compose(r["prompt"])
            self.assertIn("findings", check(r))

    def test_retry_cannot_change_reviewed_payload(self):
        r = self.record
        plan = dict(strategy="retry_after_backoff", preflight_passed=True,
                    provider_compliant=True, scope_preserved=True, change="waited",
                    request_sha256=request_digest(r))
        r["job"] = dict(max_calls=2, retry_authorized=True, attempts=[
            dict(id="a", outcome="transient", confirmed_no_output=True, next=plan)])
        self.assertIsNone(check(r))
        self.compose("A different crop.")
        self.assertIn("Retry plan", check(r))


    def test_provider_switch_and_user_correction_assignment_preflight(self):
        from retry_decision import correction_job, handoff_job
        pilot = self.record["lock"]["pilot"]
        pilot["provider"] = "example"
        source = dict(attempts=[dict(id="candidate", outcome="image", receipt=pilot)],
                      remaining_shared=4, shared_budget_id="shared")
        jobs = {"old": source}
        handoff = handoff_job(jobs, "old", "new", authorized=True,
                              source_provider="example", target_provider="Grok",
                              reason="author-approved switch")
        self.record["provider"] = "Grok"
        self.record["mode"] = "standalone"
        self.record["prompt_review"]["sha256"] = review_digest(self.record)
        self.record["remaining_shared"] = 4
        self.record["job"] = handoff
        self.assertIsNone(check(self.record))
        corrected = correction_job({"old": source}, "old", "edit", authorized=True,
                                   correction="Correct the sleeve and regenerate.",
                                   target_provider="example")
        self.record["provider"] = "example"
        self.record["mode"] = "batch"
        self.record["prompt_review"]["sha256"] = review_digest(self.record)
        self.record["job"] = corrected
        self.assertIsNone(check(self.record))

    def test_r06_distinct_source_and_active_history(self):
        from retry_decision import correction_job, decide
        source = dict(candidate_id="r06", candidate_sha256="b"*64, provider="Lavender")
        events = [dict(id=str(i), outcome="safety", specific_issue="similarity",
                       confirmed_no_output=True) for i in range(2)]
        jobs = {"art": dict(attempts=[dict(outcome="image", receipt=source)]),
                "active": dict(provider=self.record["provider"], attempts=events)}
        def create(key="new", candidate="r06"):
            return correction_job(jobs, "active", key, authorized=True,
                                  correction="Rearrange the composition and regenerate",
                                  candidate_assignment_id="art", candidate_id=candidate)
        with self.assertRaises(ValueError):
            create(candidate="absent")
        job = self.record["job"] = create()
        self.assertEqual((job["attempts"], job["max_calls"]), ([], 5))
        self.assertEqual(job["source_candidate_sha256"], "b"*64)
        self.assertIn("provider decision", check(self.record))
        self.assertEqual(decide(job)["action"], "HOLD")
        self.assertIs(job, create())
        self.assertEqual(len(events), 2)
        for event in events:
            self.assertFalse(create()["safety_clearance"])
            event["provider_resolution"] = dict(verified=True, status="withdrawn_by_provider",
                                                attempt_id=event["id"], evidence="synthetic receipt")
        self.assertIs(job, create())
        self.assertIsNone(check(self.record))
        job["remaining_shared"] = 0
        self.assertIn("shared", check(self.record))

    def test_installed_revision(self):
        import tempfile
        from pathlib import Path
        from unittest.mock import patch
        with tempfile.TemporaryDirectory() as root, patch("check_preflight.__file__",
                str(Path(root)/"scripts"/"check_preflight.py")):
            entry = Path(root)/"SKILL.md"
            for pin in ["", "0"*40, self.record["repository_commit"]]:
                entry.write_text("---\nname: draconia-illustration\n---\nChatGPT edition "
                                 f"Package revision `{pin}`")
                self.assertEqual(check(self.record) is None, pin == self.record["repository_commit"])
