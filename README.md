# HivePoint ML

Python research and inference code for HivePoint API auto-categorization.

## Layout

- `ml-categorization/` - research prototype, taxonomy, synthetic dataset, baselines, metrics, and experiment reports.
- `ml-service/` - FastAPI inference wrapper used by the HivePoint backend MVP.

The production MVP path is:

```text
Seller Studio -> hivepoint-backend -> ml-service -> embeddings classifier
```

The research path is:

```text
ml-categorization/compare.py -> rule-based vs embeddings vs zero-shot metrics
```

## Local Setup

Create or reuse a Python virtual environment in `ml-categorization/.venv`.

```powershell
cd d:\diplom\hivepoint-ml\ml-categorization
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pip install -r ..\ml-service\requirements.txt
```

Model downloads are cached under `hf-cache/` when using the provided run scripts. The cache is intentionally ignored by git.

## Run Research Comparison

```powershell
cd d:\diplom\hivepoint-ml\ml-categorization
.\.venv\Scripts\python.exe compare.py --split test --report reports/latest_results.md
```

Faster run without the zero-shot baseline:

```powershell
.\.venv\Scripts\python.exe compare.py --split test --skip-zero-shot --report reports/latest_results.md
```

## Run MVP Inference Service

```powershell
cd d:\diplom\hivepoint-ml\ml-service
.\run_gpu.ps1
```

The service listens on `http://127.0.0.1:8001`.

Health check:

```powershell
Invoke-RestMethod http://127.0.0.1:8001/health
```

Example inference request:

```powershell
Invoke-RestMethod `
  -Method Post `
  -Uri http://127.0.0.1:8001/classify `
  -ContentType "application/json" `
  -Body (@{
    title = "Email validation API"
    description = "Checks email domains, MX records, and disposable mailboxes."
    topKTags = 3
  } | ConvertTo-Json)
```

## Backend Integration

The backend calls:

```text
POST ${ML_SERVICE_URL}/classify
```

Default backend env values:

```env
ML_SUGGESTIONS_ENABLED=true
ML_SERVICE_URL=http://127.0.0.1:8001
ML_REQUEST_TIMEOUT_MS=10000
```
