$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
if (-not $env:COLIN_OWNER_UID) { throw 'Set COLIN_OWNER_UID before starting Colin.' }
python -c "import google.cloud.firestore"
if ($LASTEXITCODE -ne 0) { throw 'Install requirements-cloud.txt first.' }
python cloud_worker.py
