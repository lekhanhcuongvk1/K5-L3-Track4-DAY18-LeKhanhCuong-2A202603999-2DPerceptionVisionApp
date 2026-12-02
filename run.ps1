param([ValidateSet('app','data','train','evaluate','verify','test')][string]$Task = 'app')
$ErrorActionPreference = 'Stop'
$env:PYTHONUTF8 = '1'
Set-Location $PSScriptRoot
$LabVenv = Join-Path $env:TEMP 'ai20k-day18-gaugewatch'
$LabPython = Join-Path $LabVenv 'Scripts/python.exe'
if (-not (Test-Path -LiteralPath $LabPython)) {
    python -m venv $LabVenv
    if ($LASTEXITCODE -ne 0) { throw 'Không tạo được venv' }
    & $LabPython -m pip install -r requirements-lock.txt
    if ($LASTEXITCODE -ne 0) { throw 'Không cài được thư viện' }
}
switch ($Task) {
    'app' { & $LabPython -m gauge.app }
    'data' { & $LabPython -m gauge.data }
    'train' { & $LabPython -m gauge.train }
    'evaluate' { & $LabPython -m gauge.evaluate }
    'verify' { & $LabPython verify.py }
    'test' { & $LabPython -m unittest discover -s tests -v }
}
if ($LASTEXITCODE -ne 0) { throw "Task $Task failed" }
