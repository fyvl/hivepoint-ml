$ProjectRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$WorkspaceRoot = Split-Path -Parent $ProjectRoot

$env:HF_HOME = Join-Path $WorkspaceRoot "hf-cache"
$env:ML_DEVICE = "cuda:0"

& (Join-Path $ProjectRoot ".venv\Scripts\python.exe") (Join-Path $ProjectRoot "compare.py")
