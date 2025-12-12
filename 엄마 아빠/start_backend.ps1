# 백엔드 서버 시작 스크립트

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Kick.com Viewbot 백엔드 서버 시작" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# 가상환경 확인
if (-not (Test-Path "venv\Scripts\python.exe")) {
    Write-Host "✗ 가상환경이 없습니다." -ForegroundColor Red
    Write-Host "  먼저 install.ps1을 실행하여 설치하세요." -ForegroundColor Yellow
    exit 1
}

# 가상환경 활성화
Write-Host "[1/3] 가상환경 활성화 중..." -ForegroundColor Yellow
& "venv\Scripts\Activate.ps1"
if ($LASTEXITCODE -ne 0) {
    Write-Host "✗ 가상환경 활성화 실패" -ForegroundColor Red
    exit 1
}
Write-Host "✓ 가상환경 활성화 완료" -ForegroundColor Green

# 토큰 파일 확인
Write-Host "[2/3] 토큰 파일 확인 중..." -ForegroundColor Yellow
if (-not (Test-Path "kick_tokens.json")) {
    Write-Host "⚠ kick_tokens.json 파일이 없습니다." -ForegroundColor Yellow
    Write-Host "  빈 토큰 파일을 생성합니다..." -ForegroundColor Yellow
    @[] | ConvertTo-Json | Out-File -FilePath "kick_tokens.json" -Encoding UTF8
    Write-Host "  kick_tokens.json 파일을 열어 토큰을 추가하세요." -ForegroundColor Yellow
} else {
    Write-Host "✓ 토큰 파일 존재" -ForegroundColor Green
}

# 백엔드 서버 시작
Write-Host "[3/3] 백엔드 서버 시작 중..." -ForegroundColor Yellow
Write-Host ""
Write-Host "서버는 http://localhost:5000 에서 실행됩니다." -ForegroundColor Cyan
Write-Host "종료하려면 Ctrl+C를 누르세요." -ForegroundColor Yellow
Write-Host ""

# 서버 실행
python CORRECT_2222_VIEWBOT.py

