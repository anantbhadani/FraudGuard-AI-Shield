# FraudGuard AI Shield

Hybrid fraud-detection demonstration using XGBoost, Isolation Forest, rule-based signals, a Flask API and a static dashboard.

## Deployment

- **GitHub Pages dashboard:** https://anantbhadani.github.io/FraudGuard-AI-Shield/
- **Python API:** deploy with the included `render.yaml` or Dockerfile.
- GitHub Pages hosts only static frontend files; it cannot run Flask/Python.
- After deploying the API, copy its HTTPS base URL (without a trailing slash) into `frontend/config.js` as `window.FRAUDGUARD_API_URL`, then commit the change.
- In repository Settings → Pages, select **GitHub Actions** as the build and deployment source. The workflow runs tests before publishing `frontend/`.

## Run locally

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python app.py
```

Open the frontend through a local static server and set `frontend/config.js` to `http://localhost:5000`.

## API

- `GET /health`: service/model readiness.
- `GET /metrics`: holdout evaluation report.
- `POST /predict`: validated transaction prediction.
- `POST /feedback`: explicitly confirm a transaction as legitimate; only this action updates behavioural history.
- `POST /upload`: validate and train from a CSV (5 MB maximum).
- `GET /stream`: historical demo samples, **not** a live payment-network stream.

Training CSV required columns: `transaction_amount, location_change, device_type, is_fraud`; optional `status` must be Success, Failed or Pending. At least 20 rows and both target classes are required.

## Model limitations

The stratified random holdout reports precision, recall, F1, confusion matrix, ROC-AUC and PR-AUC. The included synthetic labels are generated using signals related to model features and may cause shortcut learning; metrics on this dataset are pipeline checks, not proof of banking-grade performance. Risk values are heuristic indicators and are not calibrated fraud probabilities. The demo does not block payments or connect to a bank.

## Tests

```bash
pytest -q
```
