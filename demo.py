from src.guardrails import evaluate_feature_batch, render_markdown_report


if __name__ == "__main__":
    sample = {
        "freshness_minutes": 14,
        "contract_breaking": False,
        "feature_drift_score": 0.08,
        "null_ratio": 0.01,
        "backfill_available": True,
    }
    result = evaluate_feature_batch(sample, dry_run=True)
    print(render_markdown_report("trainline_ranker_features", result))
