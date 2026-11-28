$ErrorActionPreference = 'Stop'

$repoRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$dockerCmd = Get-Command docker -ErrorAction SilentlyContinue
if (-not $dockerCmd) {
    throw 'Docker was not found on PATH. Install and start Docker Desktop, then retry.'
}

$envPath = Join-Path $repoRoot '.env'
if (-not (Test-Path $envPath)) {
    Copy-Item (Join-Path $repoRoot '.env.example') $envPath
    Write-Host 'Created .env from .env.example. Add a Gemini API key there to enable Gemini features.'
}

Write-Host 'Starting the full SmartKarbantarto stack (PostgreSQL, Mailpit, API, frontend)...'
Push-Location $repoRoot
try {
    & $dockerCmd.Source compose up --build -d --wait --wait-timeout 180
    if ($LASTEXITCODE -ne 0) {
        throw 'Docker Compose could not start the application. Check the service logs with: docker compose logs'
    }
}
finally {
    Pop-Location
}

Write-Host ''
Write-Host 'SmartKarbantarto is running:'
Write-Host '  - Frontend: http://localhost:5173'
Write-Host '  - API docs: http://localhost:8000/docs'
Write-Host '  - Mailpit: http://localhost:8025'
Write-Host '  - Demo users: lako1@demo.local / szerelo1@demo.local / admin@demo.local'
Write-Host '  - Password: demo1234'
Write-Host ''
Start-Process 'http://localhost:5173'
Write-Host 'To stop the services, run: docker compose down'
