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
