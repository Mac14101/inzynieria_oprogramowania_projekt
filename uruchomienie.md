// BACKEND

$env:Path = [Environment]::GetEnvironmentVariable('Path', 'Machine') + ';' + [Environment]::GetEnvironmentVariable('Path', 'User') + ";$env:LOCALAPPDATA\Microsoft\WinGet\Links"

py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r backend/requirements.txt

New-Item -ItemType Directory -Force -Path .\backend\models | Out-Null
if (-not (Test-Path .\backend\models\face_yolov8n.pt)) {
    .\.venv\Scripts\python.exe -c "import urllib.request; urllib.request.urlretrieve('[https://huggingface.co/Bingsu/adetailer/resolve/28f92e2e0604c8f6e1c112a6c7585d505e86259a/face_yolov8n.pt](https://huggingface.co/Bingsu/adetailer/resolve/28f92e2e0604c8f6e1c112a6c7585d505e86259a/face_yolov8n.pt)', 'backend/models/face_yolov8n.pt')"
}

$env:PLATE_MODEL_PATH = (Resolve-Path .\backend\models\plate-koushim.pt).Path
$env:PLATE_MODEL_SHA256 = "2d95861825bb4184404344c9cf809f40fd31dba785fe54e8ba5b9a3583789822"
$env:FACE_MODEL_PATH = (Resolve-Path .\backend\models\face_yolov8n.pt).Path
$env:FACE_MODEL_SHA256 = (Get-FileHash .\backend\models\face_yolov8n.pt -Algorithm SHA256).Hash.ToLower()

.\.venv\Scripts\python.exe -m uvicorn backend.app.main:app --reload



// FRONTEND

Set-Location frontend
npm.cmd install
npm.cmd run dev