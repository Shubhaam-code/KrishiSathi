# Analytics, Logging and Monitoring

## Profit comparison

`POST /api/v1/profit/compare` accepts crop, acreage, yield per acre, mandi price, itemized costs and optional AI scenario assumptions. The response includes traditional and AI-assisted yield, revenue, cost, profit, ROI, margin, break-even price and the incremental profit. The AI scenario percentages are explicitly assumptions, not guarantees. Currency is INR.

## Structured logs

The application uses Python's logging framework and emits JSON records containing UTC timestamp, severity, logger and message. HTTP access records add request ID, method, path, status and duration. Set `LOG_LEVEL=DEBUG|INFO|WARNING|ERROR` to adjust verbosity. Set `KRISHISATHI_LOG_FILE=logs/krishisathi.jsonl` to enable a 5 MB rotating log file with five backups. Avoid logging farmer personal data, uploaded image bytes, credentials or tokens.

## Dashboard

The React analytics dashboard requests yield, market and profit data from the v1 API and provides responsive KPI cards, a revenue/cost comparison and CSV export. Configure `VITE_API_BASE_URL` if the backend is not at `http://localhost:8000/api/v1`.
