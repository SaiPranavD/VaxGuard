$ErrorActionPreference = 'Stop'
Push-Location $PSScriptRoot
try {
    & .\.venv\Scripts\python.exe -m uvicorn vaxguard.api:app --host 127.0.0.1 --port 8000
    if ($LASTEXITCODE) { throw 'Backend failed' }
} finally { Pop-Location }
