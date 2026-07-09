param(
    [int]$Port = 8501,
    [string]$PythonExecutable = "python"
)

$ErrorActionPreference = "Stop"

function Write-Step {
    param([string]$Message)
    Write-Host ""
    Write-Host "==> $Message" -ForegroundColor Cyan
}

function Test-HttpEndpoint {
    param([int]$TargetPort)
    try {
        $response = Invoke-WebRequest -Uri "http://localhost:$TargetPort" -UseBasicParsing -TimeoutSec 2
        return $response.StatusCode -ge 200 -and $response.StatusCode -lt 500
    }
    catch {
        return $false
    }
}

function Test-TcpPort {
    param([int]$TargetPort)
    $client = [System.Net.Sockets.TcpClient]::new()
    try {
        $connection = $client.ConnectAsync("127.0.0.1", $TargetPort)
        if (-not $connection.Wait(500)) {
            return $false
        }
        return $client.Connected
    }
    finally {
        $client.Dispose()
    }
}

$ProjectRoot = Split-Path -Parent $PSScriptRoot
Set-Location $ProjectRoot

if (-not (Test-Path -LiteralPath "data/gold/mart_pipeline_health.csv")) {
    Write-Step "Pipeline outputs missing; running pipeline first"
    & $PythonExecutable -m src.pipeline
}

if (Test-HttpEndpoint -TargetPort $Port) {
    Write-Step "Streamlit dashboard is already running at http://localhost:$Port"
    return
}

if (Test-TcpPort -TargetPort $Port) {
    throw "Port $Port is already in use by another process. Use .\scripts\run_dashboard.ps1 -Port 8502 or stop the process using port $Port."
}

Write-Step "Starting Streamlit dashboard on http://localhost:$Port"
& $PythonExecutable -m streamlit run streamlit_app/app.py --server.port $Port
