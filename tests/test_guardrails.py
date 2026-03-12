import unittest

from src.guardrails import (
    evaluate_feature_batch,
    render_markdown_report,
    summarize_batches,
)


class GuardrailTests(unittest.TestCase):
    def test_manual_review_when_contract_breaks_and_feature_drift_is_high(self):
        batch = {
            "freshness_minutes": 8,
            "contract_breaking": True,
            "feature_drift_score": 0.39,
            "null_ratio": 0.01,
            "backfill_available": True,
        }

        result = evaluate_feature_batch(batch, dry_run=False)

        self.assertEqual(result["decision"], "manual_review")
        self.assertIn("contract", " ".join(result["reasons"]).lower())

    def test_retry_when_freshness_slips_but_backfill_can_recover_batch(self):
        batch = {
            "freshness_minutes": 42,
            "contract_breaking": False,
            "feature_drift_score": 0.09,
            "null_ratio": 0.02,
            "backfill_available": True,
        }

        result = evaluate_feature_batch(batch, dry_run=True)

        self.assertEqual(result["decision"], "retry")
        self.assertTrue(result["dry_run"])
        self.assertIn("freshness", " ".join(result["reasons"]).lower())

    def test_summary_counts_release_states(self):
        rows = [
            {"decision": "feature_ready"},
            {"decision": "retry"},
            {"decision": "manual_review"},
            {"decision": "feature_ready"},
        ]

        self.assertEqual(
            summarize_batches(rows),
            {"feature_ready": 2, "retry": 1, "manual_review": 1},
        )

    def test_markdown_report_includes_decision_and_metrics(self):
        result = {
            "decision": "feature_ready",
            "dry_run": True,
            "reasons": ["Feature pipeline guardrails passed."],
            "metrics": {
                "freshness_minutes": 11,
                "feature_drift_score": 0.07,
                "null_ratio": 0.01,
            },
        }

        report = render_markdown_report("trainline_ranker_features", result)

        self.assertIn("# Trainline Feature Pipeline Report: trainline_ranker_features", report)
        self.assertIn("`feature_ready`", report)
        self.assertIn("feature_drift_score", report)
        self.assertIn("Feature pipeline guardrails passed.", report)


if __name__ == "__main__":
    unittest.main()
