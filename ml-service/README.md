# HivePoint ML Service

FastAPI wrapper for the API category/tag suggestion prototype.

## Local GPU Run

The current local setup reuses `../ml-categorization/.venv`, where CUDA PyTorch
is already installed.

```powershell
cd d:\diplom\ml-service
.\run_gpu.ps1
```

The service listens on `http://127.0.0.1:8001`.

```http
GET  /health
POST /classify
```

Example request:

```json
{
  "title": "Email validation API",
  "description": "Checks email domains, MX records, and disposable mailboxes.",
  "topKTags": 3
}
```
