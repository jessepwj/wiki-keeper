<#
.SYNOPSIS
    Register a wiki-keeper lane script as a recurring Windows Scheduled Task.

.DESCRIPTION
    A generic template for scheduling a deterministic lane (e.g. a health check) on Windows.
    The vault root and the lane script are resolved relative to this file, so there are no
    hard-coded paths to edit. Adapt the trigger and arguments to your lane.

    This registers a daily task. For other cadences, change the -Daily trigger below
    (see New-ScheduledTaskTrigger: -Weekly, -Once, etc.).

.PARAMETER TaskName
    Name of the scheduled task to create or replace.

.PARAMETER ScriptPath
    Path to the Python lane script to run (relative paths are resolved from the current directory).

.PARAMETER ScriptArgs
    Extra arguments passed to the lane script (e.g. "--vault `"$HOME\notes`"").

.PARAMETER At
    Daily start time, 24h "HH:mm".

.PARAMETER Python
    Python executable to use. Defaults to "python".

.PARAMETER RunNow
    Also run the task once immediately after registering it.

.EXAMPLE
    ./windows-task-scheduler.ps1 -TaskName "VaultHealthCheck" `
        -ScriptPath "../lanes/health_check.py" `
        -ScriptArgs '--vault "$HOME\notes" --report "$HOME\notes\wiki\meta\lint-report.md"' `
        -At "06:15" -RunNow
#>

[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)] [string] $TaskName,
    [Parameter(Mandatory = $true)] [string] $ScriptPath,
    [string] $ScriptArgs = "",
    [string] $At = "06:15",
    [string] $Python = "python",
    [switch] $RunNow
)

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

# Resolve the lane script to an absolute path.
$resolvedScript = (Resolve-Path -LiteralPath $ScriptPath).Path
$workingDir = Split-Path -Parent $resolvedScript

# Build the action: python <script> <args>, started in the script's directory.
$argLine = "`"$resolvedScript`""
if ($ScriptArgs) { $argLine += " $ScriptArgs" }

$action  = New-ScheduledTaskAction -Execute $Python -Argument $argLine -WorkingDirectory $workingDir
$trigger = New-ScheduledTaskTrigger -Daily -At $At
$settings = New-ScheduledTaskSettingsSet `
    -StartWhenAvailable `
    -DontStopOnIdleEnd `
    -ExecutionTimeLimit (New-TimeSpan -Hours 1)

# Replace any existing task with the same name.
if (Get-ScheduledTask -TaskName $TaskName -ErrorAction SilentlyContinue) {
    Unregister-ScheduledTask -TaskName $TaskName -Confirm:$false
}

Register-ScheduledTask `
    -TaskName $TaskName `
    -Action $action `
    -Trigger $trigger `
    -Settings $settings `
    -Description "wiki-keeper lane: $TaskName (daily at $At)" | Out-Null

Write-Host "[OK] Registered scheduled task '$TaskName' (daily at $At)."
Write-Host "     Runs: $Python $argLine"
Write-Host "     Start in: $workingDir"

if ($RunNow) {
    Start-ScheduledTask -TaskName $TaskName
    Write-Host "[OK] Triggered '$TaskName' once now."
}
