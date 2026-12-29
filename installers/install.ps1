Param(
  [string]$Scope = "project",
  [string]$Host = "auto",
  [switch]$Force
)
$ErrorActionPreference = "Stop"
$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$BcRoot = Resolve-Path (Join-Path $ScriptDir "..")
$Py = Join-Path $BcRoot ".venv\Scripts\python.exe"
if (-not (Test-Path $Py)) { $Py = "python" }
$ArgsList = @((Join-Path $ScriptDir "install.py"), "--scope", $Scope, "--host", $Host)
if ($Force) { $ArgsList += "--force" }
Write-Host "=== BEGIN CUT v1.0.0 Windows Installer ==="
& $Py @ArgsList
& $Py (Join-Path $BcRoot "begin_cut.py") setup
