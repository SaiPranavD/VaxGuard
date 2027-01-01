Push-Location $PSScriptRoot
try {
    if (Get-NetTCPConnection -LocalPort 8010 -State Listen -ErrorAction SilentlyContinue) {
        throw "Stop the existing demo on port 8010 before pairing."
    }
    & .\.venv\Scripts\python.exe -m vaxguard.connect
} finally { Pop-Location }
