# KrishiSathi Testing & Quality Guide

## Environment

Use Python 3.12 (the project also supports the Python versions declared by its dependencies). Create a virtual environment and install development dependencies:

```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements-dev.txt
```

## Test layout

- `tests/test_*.py`: backend unit and component tests.
- `tests/integration/`: multi-endpoint farmer workflow tests using FastAPI TestClient and isolated fixtures.
- `tests/benchmarks/`: latency and model-quality benchmark helpers.
- `ml/tests/`: ML preprocessing, training, evaluation and inference tests.

Run all tests with `pytest`. Generate a coverage report with `pytest --cov=src --cov-report=term-missing --cov-report=html`; open `htmlcov/index.html` locally.

## Performance and model metrics

Run the API smoke benchmark with `python -m tests.benchmarks.benchmark_api`. It reports mean, median, p95, minimum and maximum request latency. Use `regression_metrics(actual, predicted)` for MAE, RMSE and R²; use `classification_metrics(actual, predicted)` for accuracy and macro precision/recall/F1. For disease model evaluation, use the existing `ml/evaluation/evaluate_model.py` pipeline and retain its held-out split and class mapping. Compare results only when dataset split and model version match.

## Data quality

`src.validators.schemas` provides strict Pydantic schemas for soil and weather observations. `src.validators.quality.inspect_image` rejects empty, oversized, unsupported and undersized images, then returns blur/brightness diagnostics. Quality warnings should prompt recapture rather than silently modifying source data.

## Integration coverage

`tests/integration/test_farmer_workflow.py` exercises health, yield prediction, fertilizer recommendation, profit estimation and profit scenario comparison without requiring a live ML checkpoint or PostgreSQL service. Database-specific tests use temporary SQLite databases. External IoT devices and model checkpoints should be mocked in CI; add hardware/model-backed smoke tests as a separate opt-in job.

## CI

`.github/workflows/tests.yml` runs pytest with coverage and builds/lints the React frontend on pushes and pull requests. CI uploads `coverage.xml` as an artifact. Keep tests deterministic and do not commit secrets, datasets, or trained model weights.
