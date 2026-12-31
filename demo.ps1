Push-Location $PSScriptRoot
try {
    & .\.venv\Scripts\python.exe -m uvicorn vaxguard.demo:app --host 127.0.0.1 --port 8010
} finally { Pop-Location }
