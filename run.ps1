param(
  [string]$Video = "",
  [switch]$Webcam,
  [switch]$DrawVehicles,
  [string]$Device = ""
)

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

if (-not (Test-Path ".venv\Scripts\python.exe")) {
  throw "Virtualenv not found. Run: .\setup.ps1"
}

$argsList = @()
if ($Webcam -or (-not $Video)) { $argsList += "--webcam" }
if ($Video) { $argsList += "--video"; $argsList += $Video }
if ($DrawVehicles) { $argsList += "--draw-vehicles" }
if ($Device) { $argsList += "--device"; $argsList += $Device }

& .\.venv\Scripts\python.exe main.py @argsList
