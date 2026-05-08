$ServiceRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$WorkspaceRoot = Split-Path -Parent $ServiceRoot
$Python = Join-Path $WorkspaceRoot "ml-categorization\.venv\Scripts\python.exe"

$env:HF_HOME = Join-Path $WorkspaceRoot "hf-cache"
$env:ML_DEVICE = "cuda:0"

& $Python -m uvicorn app:app --app-dir $ServiceRoot --host 127.0.0.1 --port 8001
