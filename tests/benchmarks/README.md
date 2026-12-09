# Benchmarks

- `python -m tests.benchmarks.benchmark_api` measures health endpoint latency through FastAPI TestClient.
- `benchmark_metrics.regression_metrics` computes MAE, RMSE and R² for yield prediction.
- `benchmark_metrics.classification_metrics` computes accuracy and macro precision, recall and F1 for disease classification.

Record model name/version, dataset split, hardware and sample count alongside benchmark output before comparing runs. The API latency smoke benchmark is a local regression indicator, not a production load test.
