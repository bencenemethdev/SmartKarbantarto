$ErrorActionPreference = 'Stop'

$repoRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$backendDir = Join-Path $repoRoot 'backend'
$frontendDir = Join-Path $repoRoot 'frontend'

$pythonCmd = Get-Command python -ErrorAction SilentlyContinue
if (-not $pythonCmd) {
    throw 'Python was not found on PATH. Install Python 3.12+ and ensure it is available as python.'
}

$npmCmd = Get-Command npm.cmd -ErrorAction SilentlyContinue
if (-not $npmCmd) {
    $npmCmd = Get-Command npm -ErrorAction SilentlyContinue
}
if (-not $npmCmd) {
    throw 'npm was not found on PATH. Install Node.js and ensure it is available as npm.'
}

$npmPath = $npmCmd.Source
$pwshCmd = Get-Command powershell -ErrorAction SilentlyContinue
if (-not $pwshCmd) {
    $pwshCmd = Get-Command pwsh -ErrorAction SilentlyContinue
}

Write-Host 'Starting the PoC backend...'
$backendProcess = Start-Process -FilePath $pythonCmd.Source -ArgumentList @('-m', 'uvicorn', 'app.poc:app', '--host', '127.0.0.1', '--port', '8000') -WorkingDirectory $backendDir -PassThru

Write-Host 'Starting the PoC frontend...'
if ($npmPath -like '*.ps1' -and $pwshCmd) {
    $frontendProcess = Start-Process -FilePath $pwshCmd.Source -ArgumentList @('-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', $npmPath, 'run', 'dev', '--', '--host', '127.0.0.1', '--port', '5173') -WorkingDirectory $frontendDir -PassThru
} else {
    $frontendProcess = Start-Process -FilePath $npmPath -ArgumentList @('run', 'dev', '--', '--host', '127.0.0.1', '--port', '5173') -WorkingDirectory $frontendDir -PassThru
}

Write-Host ''
Write-Host 'PoC is running:'
Write-Host '  - Backend: http://127.0.0.1:8000/docs'
Write-Host '  - Frontend: http://127.0.0.1:5173'
Write-Host '  - Demo users: lako1@demo.local / szerelo1@demo.local / admin@demo.local, password demo1234'
Write-Host ''
Start-Sleep -Seconds 2
Start-Process 'http://127.0.0.1:5173'
Write-Host 'Opening the frontend in your default browser...'
Write-Host 'Press Ctrl+C in this terminal to stop both services.'

try {
    Wait-Process -Id $backendProcess.Id, $frontendProcess.Id
}
finally {
    if (-not $backendProcess.HasExited) { Stop-Process -Id $backendProcess.Id -Force }
    if (-not $frontendProcess.HasExited) { Stop-Process -Id $frontendProcess.Id -Force }
}
