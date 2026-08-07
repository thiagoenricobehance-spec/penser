$ErrorActionPreference = "Stop"

$venvPython = Join-Path $PSScriptRoot ".venv\Scripts\python.exe"

if (Test-Path -LiteralPath $venvPython) {
    & $venvPython -m penser
    exit $LASTEXITCODE
}

$env:PYTHONPATH = Join-Path $PSScriptRoot "src"
python -m penser
