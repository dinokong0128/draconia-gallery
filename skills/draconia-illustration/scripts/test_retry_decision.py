import unittest
from retry_decision import decide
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
        self.assertEqual(check(*attempts, image(4))["action"], "HOLD")
        self.assertEqual(check(*attempts, image(4, 93))["action"], "READY_FOR_REVIEW")

    def test_authorization(self):
        self.assertEqual(check(image(1), retry_authorized=False)["action"], "HOLD")
        self.assertEqual(check(image(1), max_calls=1)["action"], "HOLD")

    def test_generic_refusal(self):
        for issue in (None, "other", "unknown", "moderation_blocked"):
            event = dict(id="1", outcome="safety", specific_issue=issue, revision_permitted=True)
            self.assertEqual(check(event)["action"], "HOLD")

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


if __name__ == "__main__":
    unittest.main()
