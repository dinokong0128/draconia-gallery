import unittest
from check_preflight import check, review_digest
from test_validate_style_receipt import receipt


class TestPreflight(unittest.TestCase):
    def setUp(self):
        pilot = receipt()
        self.record = {k: pilot[k] for k in ("scope", "scene_id", "provider", "model",
                                             "settings", "repository_commit", "preset")}
        self.record.update(mode="batch", authorized=True, pending=False,
                           job=dict(max_calls=1, retry_authorized=False, attempts=[]),
                           lock=dict(revision="a", compatible=True, pilot=pilot),
                           required=["A"], references=[dict(id="A", role="anchor", primary=True,
                               standalone=True, verified=True, deliverable=True)])

        self.record["prompt_review"] = dict(before_drafting=True, before_sending=True,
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
        self.assertIsNone(check(self.record))

    def test_name_and_lettering(self):
        self.compose("Show ROWAN in the doorway.")
        self.assertIn("names", check(self.record))
        self.compose('Letter exactly “Rowan!”')
        self.record["prompt_review"]["name_review"] = "Verbatim approved lettering"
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
        job = handoff_job(jobs, "A", "B", authorized=True)
        self.record["job"] = job
        self.assertIsNone(check(self.record))
        self.assertEqual((job["attempts"], job["max_calls"]), ([], 4))
        job["attempts"].append(dict(id="new", outcome="transient", confirmed_no_output=True))
        self.assertEqual(decide(job)["action"], "PREPARE")
        self.assertIs(job, handoff_job(jobs, "A", "B", authorized=True))
        self.assertEqual(len(job["attempts"]), 1)
        self.assertEqual(sender["attempts"][0]["id"], "old")
        self.assertFalse(handoff_job(jobs, "B", "C", authorized=True, max_calls=1)["retry_authorized"])
        for target, auth in [("A", True), ("D", False), ("C", True)]:
            with self.assertRaises(ValueError):
                handoff_job(jobs, "A", target, authorized=auth)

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
            preflight_passed=True, provider_compliant=True, scope_preserved=True, change="waited")
        self.assertIsNone(check(dict(self.record, job=job)))
