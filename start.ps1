# Kick.com Viewbot 시작 스크립트 (Windows PowerShell)

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Kick.com Viewbot 시작" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# 가상환경 활성화
Write-Host "[1/2] Python 가상환경 활성화 중..." -ForegroundColor Yellow
if (Test-Path "venv\Scripts\Activate.ps1") {
    & .\venv\Scripts\Activate.ps1
    Write-Host "✓ 가상환경 활성화 완료" -ForegroundColor Green
} else {
    Write-Host "✗ 가상환경을 찾을 수 없습니다. install.ps1을 먼저 실행하세요." -ForegroundColor Red
    exit 1
}

# 백엔드 시작
Write-Host "[2/2] 백엔드 서버 시작 중..." -ForegroundColor Yellow
Write-Host "  백엔드는 http://localhost:5000 에서 실행됩니다." -ForegroundColor Cyan
Write-Host "  프론트엔드는 별도 터미널에서 'cd designbot && npm run dev' 실행하세요." -ForegroundColor Cyan
Write-Host ""

# 백엔드 실행
python CORRECT_2222_VIEWBOT.py

