# Trainline ML Feature Pipeline POC

Small Python POC for resilient ML-feature data pipeline release checks aligned to the Trainline Senior Data Engineer - ML Workloads role.

## Scope

- classify feature batches as `feature_ready`, `retry`, or `manual_review`
- catch freshness, contract, null-rate, and feature-drift regressions before downstream ML use
- support dry-run release checks and stakeholder-readable markdown summaries

## Test

```bash
$env:PYTHONPATH='.'
python -m pytest --cov=src --cov-report=term-missing -q
```
