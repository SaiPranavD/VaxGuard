param([switch]$Offline)
$ErrorActionPreference = 'Stop'
Push-Location $PSScriptRoot
try {
    if (!(Test-Path .venv\Scripts\python.exe)) {
        python -m venv .venv
        if ($LASTEXITCODE) { throw 'Python environment creation failed' }
    }
    $python = '.\.venv\Scripts\python.exe'
    $options = @()
    if ($Offline) { $options = @('--no-index') }
    & $python -m pip install --disable-pip-version-check -r requirements.txt @options
    if ($LASTEXITCODE) { throw 'Dependency installation failed' }
    & $python -m pip check
    if ($LASTEXITCODE) { throw 'Dependency validation failed' }
    & $python -m vaxguard migrate
    if ($LASTEXITCODE) { throw 'Database migration failed' }
} finally { Pop-Location }
Push-Location $PSScriptRoot
try {
    if (!$Offline) {
        npm ci
        if ($LASTEXITCODE) { throw 'Frontend dependencies failed' }
    }
    $env:NEXT_TELEMETRY_DISABLED = '1'
    npm run build
    if ($LASTEXITCODE) { throw 'Frontend build failed' }
} finally { Pop-Location }
