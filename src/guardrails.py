def evaluate_feature_batch(batch, dry_run=False):
    reasons = []

    if batch.get("freshness_minutes", 0) > 30:
        reasons.append("Freshness threshold exceeded for the feature batch.")

    if batch.get("contract_breaking"):
        reasons.append("Contract-breaking schema change detected for downstream consumers.")

    if batch.get("feature_drift_score", 0) >= 0.25:
        reasons.append("Feature drift score exceeded the release threshold.")

    if batch.get("null_ratio", 0) >= 0.05:
        reasons.append("Null ratio exceeded the feature quality threshold.")

    if any("contract" in reason.lower() for reason in reasons) or any(
        "drift" in reason.lower() for reason in reasons
    ):
        decision = "manual_review"
    elif reasons and batch.get("backfill_available", False):
        decision = "retry"
    elif reasons:
        decision = "manual_review"
    else:
        decision = "feature_ready"
        reasons.append("Feature pipeline guardrails passed.")

    return {
        "decision": decision,
        "dry_run": dry_run,
        "reasons": reasons,
        "metrics": {
            "freshness_minutes": batch.get("freshness_minutes", 0),
            "feature_drift_score": batch.get("feature_drift_score", 0),
            "null_ratio": batch.get("null_ratio", 0),
        },
    }


def summarize_batches(rows):
    summary = {"feature_ready": 0, "retry": 0, "manual_review": 0}
    for row in rows:
        decision = row.get("decision")
        if decision in summary:
            summary[decision] += 1
    return summary


def render_markdown_report(pipeline_name, result):
    lines = [
        f"# Trainline Feature Pipeline Report: {pipeline_name}",
        "",
        f"- Decision: `{result['decision']}`",
        f"- Dry run: `{result['dry_run']}`",
        "- Metrics:",
    ]
    for key, value in result.get("metrics", {}).items():
        lines.append(f"  - {key}: `{value}`")
    lines.append("- Reasons:")
    for reason in result["reasons"]:
        lines.append(f"  - {reason}")
    return "\n".join(lines)
