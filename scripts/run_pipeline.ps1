param(
    [switch]$RunTests,
    [switch]$SqlSmokeCheck,
    [string]$PythonExecutable = "python"
)

$ErrorActionPreference = "Stop"

function Write-Step {
    param([string]$Message)
    Write-Host ""
    Write-Host "==> $Message" -ForegroundColor Cyan
}

$ProjectRoot = Split-Path -Parent $PSScriptRoot
Set-Location $ProjectRoot

Write-Step "Checking Python runtime"
& $PythonExecutable --version

Write-Step "Running manufacturing data platform pipeline"
& $PythonExecutable -m src.pipeline

if ($RunTests) {
    Write-Step "Running pytest validation suite"
    & $PythonExecutable -m pytest
}

if ($SqlSmokeCheck) {
    Write-Step "Running DuckDB warehouse smoke checks"
    & $PythonExecutable scripts/run_sql_smoke_check.py
}

Write-Step "Pipeline command completed"
