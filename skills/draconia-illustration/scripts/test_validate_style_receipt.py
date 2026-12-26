import json
from pathlib import Path
import unittest
from validate_style_receipt import validate, MAXIMA

def hand(side):
    return dict(observed=side, status="PASS", enlarged=True,
                arm="Cuff connects to the bent elbow below the shoulder",
                orientation="Back toward viewer, fingers up, thumb on viewer " +
                            ("left" if side == "RIGHT" else "right"),
                digits="Four fingers and thumb, distinct joints", contact="Open and free")


def receipt():
    return dict(policy_version="1.3.0", repository_commit="a"*40,
        scope="synthetic", scene_id="scene-1", preset="cinematic-anime@1.0",
        mode="pilot", provider="example", model="unknown", settings="unknown",
        prompt_revision="p1", candidate_id="example", candidate_sha256="b"*64,
        actual_image_inspected=True, reviewer="example", primary_anchor="reference A",
        benchmark_comparisons=[dict(reference="reference B", observation="example")],
        reference_delivery=dict(all_required_delivered=True, primary_anchor_standalone=True,
                                evidence="example"), lock_revision=None, lock_compatible=None,
        dimensions={k:dict(max=v, score=v, observation="example") for k,v in MAXIMA.items()},
        total=100, critical_violations=[], independent_qa="PASS", disposition="PASS",
        hand_qa=dict(candidate_sha256="b"*64, separate_pass=True, figure_count=1,
                     scan="Two raised hands, both connected", status="PASS",
                     figures=[dict(id="front", left=hand("LEFT"), right=hand("RIGHT"))]),
        next_action="ordinary author review")

class TestReceipt(unittest.TestCase):
    def test_release_template_and_policy_match(self):
        path = Path(__file__).resolve().parents[1] / "references" / "style-review-receipt.json"
        template = json.loads(path.read_text(encoding="utf-8"))
        self.assertEqual(template["policy_version"], "1.3.0")
        self.assertEqual(validate(dict(receipt(), policy_version=template["policy_version"])), [])
        self.assertTrue(validate(dict(receipt(), policy_version="1.3.0-draft")))

    def test_pass(self):
        self.assertEqual(validate(receipt()), [])
    def test_wrong_style_cannot_pass(self):
        r=receipt(); r["critical_violations"]=["wrong medium"]
        self.assertTrue(validate(r)); r["disposition"]="FAIL"; self.assertEqual(validate(r), [])
    def test_missing_anchor_blocks(self):
        r=receipt(); r["reference_delivery"]["primary_anchor_standalone"]=False
        self.assertTrue(validate(r)); r["disposition"]="BLOCKED"; self.assertEqual(validate(r), [])
    def test_batch_requires_lock(self):
        r=receipt(); r["mode"]="batch"; self.assertTrue(validate(r))
        r["lock_revision"]="lock-1"; r["lock_compatible"]=True; self.assertEqual(validate(r), [])
    def test_wrong_total(self):
        r=receipt(); r["total"]=90; self.assertTrue(validate(r))
    def test_borderline_review(self):
        r=receipt(); r["dimensions"]["face"]["score"]=10; r["total"]=85; r["disposition"]="REVIEW"
        self.assertEqual(validate(r), [])
    def test_qa_independent(self):
        r=receipt(); r["independent_qa"]="FAIL"; self.assertTrue(validate(r))
        r["disposition"]="FAIL"; self.assertEqual(validate(r), [])
    def test_uninspected_blocks(self):
        r=receipt(); r["actual_image_inspected"]=False; self.assertTrue(validate(r))
    def test_score_not_boolean(self):
        r=receipt(); r["dimensions"]["face"]["score"]=True; self.assertTrue(validate(r))

if __name__ == "__main__":
    unittest.main()
