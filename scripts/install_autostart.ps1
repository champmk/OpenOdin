# Installs OpenOdin as a hidden Scheduled Task that starts at logon.
# Run once:  powershell -ExecutionPolicy Bypass -File scripts\install_autostart.ps1
$ErrorActionPreference = "Stop"

$proj = Split-Path -Parent $PSScriptRoot
$pyw  = Join-Path $proj ".venv\Scripts\pythonw.exe"   # no-console interpreter = runs hidden
if (-not (Test-Path $pyw)) { $pyw = (Get-Command pythonw.exe).Source }

$action  = New-ScheduledTaskAction -Execute $pyw -Argument "-m openodin" -WorkingDirectory $proj
$trigger = New-ScheduledTaskTrigger -AtLogOn
$settings = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries `
    -StartWhenAvailable -RestartCount 3 -RestartInterval (New-TimeSpan -Minutes 1) `
    -ExecutionTimeLimit ([TimeSpan]::Zero)   # never auto-kill a long-running task
$principal = New-ScheduledTaskPrincipal -UserId $env:USERNAME -LogonType Interactive -RunLevel Limited

Register-ScheduledTask -TaskName "OpenOdin" -Action $action -Trigger $trigger `
    -Settings $settings -Principal $principal -Force | Out-Null

Write-Host "Installed. 'OpenOdin' will start hidden at every logon."
Write-Host "Test it now:  Start-ScheduledTask -TaskName OpenOdin"
