import unittest
from check_preflight import check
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
