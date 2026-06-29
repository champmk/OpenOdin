# Removes the OpenOdin autostart task.
#   powershell -ExecutionPolicy Bypass -File scripts\uninstall_autostart.ps1
$ErrorActionPreference = "Stop"
Unregister-ScheduledTask -TaskName "OpenOdin" -Confirm:$false
Write-Host "Removed OpenOdin autostart."
