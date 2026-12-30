import unittest

from evaluation.adjudicate import map_reviews, review_packet
from evaluation.records import case_definition_digest
from evaluation.score import paired_comparison, summarize

CONTEXT = dict(batch_id="b1", split="evaluation", case_id="c1", model="requested",
               selected_model="actual", runtime="native", host="test", repetition=1,
               status="completed", answer="Synthetic answer", elapsed_seconds=1)
CASE = dict(id="c1", artifact="Synthetic artifact", expected={"verdict": "inconclusive"})
CONTEXT["case_definition_sha256"] = case_definition_digest(CASE)


def review(run_id, *, correct=True):
    return dict(run_id=run_id, observed_verdict="inconclusive", verdict_correct=correct,
                true_positives=1, false_positives=0, false_negatives=0,
                severity=[1, 1], confidence=[1, 1], traceability=[1, 1], coverage=[1, 1])


class AdjudicationTests(unittest.TestCase):
    def test_review_packet_omits_arm_and_runtime_metadata(self):
        good = dict(CONTEXT, arm="default", run_id="execution-a")
        failed = dict(CONTEXT, arm="comparison", run_id="execution-b", status="failed")
        packet, key = review_packet([good, failed], [CASE], shuffle=lambda _: None)
        self.assertEqual(packet, [dict(review_id="review-0001", artifact="Synthetic artifact",
                                       expected=CASE["expected"], answer="Synthetic answer")])
        mapped = map_reviews([dict(review_id="review-0001", verdict_correct=True)], key)
        self.assertEqual(mapped[0]["run_id"], "execution-a")

    def test_review_packet_rejects_a_changed_answer_key(self):
        run = dict(CONTEXT, arm="default", run_id="execution")
        case = dict(CASE, expected={"verdict": "robust_within_scope"})
        with self.assertRaisesRegex(ValueError, "Case definition changed"):
            review_packet([run], [case], shuffle=lambda _: None)

    def test_metrics_do_not_pool_different_hosts_revisions_or_selected_models(self):
        rows = [
            dict(CONTEXT, arm="default", run_id="a", skill_revision="r1"),
            dict(CONTEXT, arm="default", run_id="b", host="other", skill_revision="r1"),
            dict(CONTEXT, arm="default", run_id="c", selected_model="different", skill_revision="r1"),
            dict(CONTEXT, arm="default", run_id="d", skill_revision="r2"),
        ]
        reports = summarize(rows, [review(row["run_id"]) for row in rows])
        self.assertEqual(len(reports), 4)
        self.assertTrue(all(report["scored"] == 1 for report in reports))

    def test_matches_only_comparable_scored_pairs(self):
        control = dict(CONTEXT, arm="comparison", run_id="c")
        correct = dict(CONTEXT, arm="default", run_id="d")
        other = dict(CONTEXT, arm="heavy", run_id="h", selected_model=None)
        different_batch = dict(CONTEXT, arm="light", run_id="l", batch_id="b2")
        results = paired_comparison([control, correct, other, different_batch],
                                    [review("c", correct=False), review("d"), review("h"), review("l")])
        by_arm = {result["arm"]: result for result in results}
        self.assertEqual(by_arm["default"]["matched"], 1)
        self.assertEqual(by_arm["default"]["candidate"]["correct_verdict_rate"], 1)
        self.assertEqual(by_arm["default"]["reference"]["correct_verdict_rate"], 0)
        self.assertEqual(by_arm["default"]["comparison_basis"], "observational")
        self.assertEqual(by_arm["heavy"]["unmatched"], 1)
        self.assertEqual(by_arm["light"]["unmatched"], 1)

    def test_pairs_only_arms_run_under_the_same_budget(self):
        rows = [dict(CONTEXT, arm="comparison", run_id="c", token_ceiling=1000, effort="medium"),
                dict(CONTEXT, arm="default", run_id="d", token_ceiling=1000, effort="medium"),
                dict(CONTEXT, arm="heavy", run_id="h", token_ceiling=5000, effort="medium"),
                dict(CONTEXT, arm="light", run_id="l", token_ceiling=1000, effort="high")]
        results = paired_comparison(rows, [review(row["run_id"]) for row in rows])
        by_arm = {result["arm"]: result for result in results}
        self.assertEqual((by_arm["default"]["matched"], by_arm["default"]["token_ceiling"]), (1, 1000))
        self.assertEqual((by_arm["heavy"]["matched"], by_arm["heavy"]["unmatched"]), (0, 1))
        self.assertEqual((by_arm["light"]["matched"], by_arm["light"]["unmatched"]), (0, 1))

    def test_rejects_a_comparator_shared_by_duplicate_candidates(self):
        rows = [dict(CONTEXT, arm="comparison", run_id="c"),
                dict(CONTEXT, arm="default", run_id="d1"),
                dict(CONTEXT, arm="default", run_id="d2")]
        with self.assertRaisesRegex(ValueError, "Ambiguous candidate rows"):
            paired_comparison(rows, [review("c"), review("d1"), review("d2")])

    def test_failed_comparator_does_not_receive_behavioral_score(self):
        control = dict(CONTEXT, arm="comparison", run_id="c", status="failed")
        candidate = dict(CONTEXT, arm="default", run_id="d")
        result = paired_comparison([control, candidate], [review("d")])[0]
        self.assertEqual(result["matched"], 0)
        self.assertEqual(result["unmatched"], 1)
        self.assertIsNone(result["candidate"]["correct_verdict_rate"])
