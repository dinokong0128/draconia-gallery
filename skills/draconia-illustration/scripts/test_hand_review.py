"""Synthetic regression cases. No private art or production records."""
import unittest
from copy import deepcopy

from check_preflight import check, review_digest
from retry_decision import decide
from test_validate_style_receipt import receipt
from validate_style_receipt import hand_result, validate


def action(r):
    return decide(dict(max_calls=4, retry_authorized=True,
                       attempts=[dict(id="a1", outcome="image", receipt=r)]))["action"]


class TestHandReview(unittest.TestCase):
    def setUp(self):
        self.r = receipt()
        self.qa = self.r["hand_qa"]
        self.person = self.qa["figures"][0]

    def blocked(self, r):
        self.assertEqual(hand_result(r), "BLOCKED")
        self.assertTrue(validate(r))
        self.assertEqual(action(r), "HOLD")
        pending = dict(r, independent_qa="NOT_REVIEWED", disposition="BLOCKED")
        self.assertEqual(validate(pending), [])
        self.assertEqual(action(pending), "HOLD")

    def failed(self, r):
        self.assertEqual(hand_result(r), "FAIL")
        self.assertTrue(validate(r))
        self.assertEqual(action(r), "HOLD")
        failure = dict(r, independent_qa="FAIL", disposition="FAIL")
        self.assertEqual(validate(failure), [])
        self.assertEqual(action(failure), "PREPARE")

    def test_duplicate_left_dance_and_sleeve(self):
        for points, left, right in [(94, "shoulder", "clasp"), (96, "knee", "sleeve")]:
            with self.subTest(right=right):
                r = deepcopy(self.r)
                r["total"] = points
                r["dimensions"]["face"]["score"] -= 100 - points
                person = r["hand_qa"]["figures"][0]
                person["left"]["contact"] = left
                person["right"] = dict(person["left"], contact=right)
                self.failed(r)

    def test_duplicate_right_or_swapped_hands(self):
        self.person["left"]["observed"] = "RIGHT"
        self.failed(self.r)
        self.person["right"]["observed"] = "LEFT"
        self.failed(self.r)

    def test_failed_contact_or_extra_hand(self):
        for target in (self.qa, self.person["right"]):
            target["status"] = "FAIL"
            self.failed(self.r)
            target["status"] = "PASS"

    def test_no_implicit_pass(self):
        self.r.pop("hand_qa")
        self.blocked(self.r)
        for key in self.qa:
            partial = self.qa.copy()
            del partial[key]
            self.blocked(dict(self.r, hand_qa=partial))

    def test_each_hand_needs_evidence(self):
        for side in ("left", "right"):
            for key in self.person[side]:
                with self.subTest(side=side, key=key):
                    r = deepcopy(self.r)
                    del r["hand_qa"]["figures"][0][side][key]
                    self.blocked(r)
        self.person["right"]["enlarged"] = False
        self.blocked(self.r)

    def test_uncertainty_or_missing_figure(self):
        self.person["left"]["observed"] = "UNKNOWN"
        self.blocked(self.r)
        self.person["left"]["observed"] = "LEFT"
        self.qa["figure_count"] = 2
        self.blocked(self.r)
        self.qa["figures"].append(deepcopy(self.person))
        self.blocked(self.r)
        self.qa["figures"][1]["id"] = "second"
        self.assertEqual(action(self.r), "READY_FOR_REVIEW")
        del self.qa["figures"][1]["left"]
        self.blocked(self.r)

    def test_hidden_hand_and_empty_scene(self):
        self.person["left"] = dict(observed="HIDDEN", status="PASS")
        self.blocked(self.r)
        self.person["left"]["reason"] = "Forearm goes behind the chair"
        self.assertEqual(action(self.r), "READY_FOR_REVIEW")
        self.qa.update(figure_count=0, figures=[], scan="Empty corridor, no figures")
        self.assertEqual(action(self.r), "READY_FOR_REVIEW")
        self.qa["figure_count"] = False
        self.blocked(self.r)

    def test_edit_needs_new_inspection(self):
        self.r.update(candidate_id="lettering-only", candidate_sha256="c"*64)
        self.blocked(self.r)
        self.qa.update(candidate_sha256="c"*64, separate_pass=False)
        self.blocked(self.r)
        self.qa["separate_pass"] = True
        self.assertEqual(action(self.r), "READY_FOR_REVIEW")

    def test_invalid_hand_types(self):
        for value in (None, False, [], "PASS", 1):
            self.blocked(dict(self.r, hand_qa=value))
            self.blocked(dict(self.r, hand_qa=dict(self.qa, figures=[value])))
            self.blocked(dict(self.r, hand_qa=dict(self.qa, figures=[dict(self.person, left=value)])))

    def test_batch_cannot_reuse_unchecked_pilot(self):
        r = {k: self.r[k] for k in ("scope", "scene_id", "provider", "model",
                                     "settings", "repository_commit", "preset")}
        r.update(mode="batch", authorized=True, pending=False, prompt="A wave",
                 prompt_review=dict(before_drafting=True, before_sending=True,
                 draft_findings="Verify window position", send_findings="Window at left, no lettering", character_names=[]),
                 job=dict(max_calls=1, retry_authorized=False, attempts=[]),
                 lock=dict(revision="lock-1", compatible=True, pilot=self.r),
                 attachment_limit=5, limit_source="renderer settings",
                 attachments=[dict(ids=["ref"], sha256="e"*64)],
                 required=["ref"], references=[dict(id="ref", role="anchor", primary=True,
                     standalone=True, verified=True, deliverable=True)])
        r["prompt_review"]["sha256"] = review_digest(r)
        self.assertIsNone(check(r))
        self.person["right"]["observed"] = "LEFT"
        self.assertIn("pilot", check(r))

    def test_placeholder_evidence_never_clears(self):
        for field in ("arm", "orientation", "digits", "contact"):
            r = deepcopy(self.r)
            r["hand_qa"]["figures"][0]["left"][field] = "Unknown"
            self.blocked(r)
        self.person["left"].update(observed="HIDDEN", reason="Behind chair")
        self.blocked(self.r)
