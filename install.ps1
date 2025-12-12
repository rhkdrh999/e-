# Kick.com Viewbot 설치 스크립트 (Windows PowerShell)
# 2025년 10월 기준

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Kick.com Viewbot 설치 스크립트" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Python 버전 확인
Write-Host "[1/6] Python 버전 확인 중..." -ForegroundColor Yellow
try {
    $pythonVersion = python --version 2>&1
    Write-Host "✓ $pythonVersion" -ForegroundColor Green
    
    # Python 3.10 이상인지 확인
    $versionMatch = $pythonVersion -match "Python (\d+)\.(\d+)"
    if ($versionMatch) {
        $major = [int]$matches[1]
        $minor = [int]$matches[2]
        if ($major -lt 3 -or ($major -eq 3 -and $minor -lt 10)) {
            Write-Host "✗ Python 3.10 이상이 필요합니다." -ForegroundColor Red
            exit 1
        }
    }
} catch {
    Write-Host "✗ Python이 설치되어 있지 않습니다." -ForegroundColor Red
    Write-Host "  https://www.python.org/downloads/ 에서 Python을 설치하세요." -ForegroundColor Yellow
    exit 1
}

# Node.js 버전 확인
Write-Host "[2/6] Node.js 버전 확인 중..." -ForegroundColor Yellow
try {
    $nodeVersion = node --version 2>&1
    Write-Host "✓ Node.js $nodeVersion" -ForegroundColor Green
    
    # Node.js 18 이상인지 확인
    $versionMatch = $nodeVersion -match "v(\d+)\.(\d+)"
    if ($versionMatch) {
        $major = [int]$matches[1]
        if ($major -lt 18) {
            Write-Host "✗ Node.js 18.0 이상이 필요합니다." -ForegroundColor Red
            exit 1
        }
    }
} catch {
    Write-Host "✗ Node.js가 설치되어 있지 않습니다." -ForegroundColor Red
    Write-Host "  https://nodejs.org/ 에서 Node.js를 설치하세요." -ForegroundColor Yellow
    exit 1
}

# Python 가상환경 생성
Write-Host "[3/6] Python 가상환경 생성 중..." -ForegroundColor Yellow
if (Test-Path "venv") {
    Write-Host "✓ 가상환경이 이미 존재합니다." -ForegroundColor Green
} else {
    python -m venv venv
    if ($LASTEXITCODE -eq 0) {
        Write-Host "✓ 가상환경 생성 완료" -ForegroundColor Green
    } else {
        Write-Host "✗ 가상환경 생성 실패" -ForegroundColor Red
        exit 1
    }
}

# Python 의존성 설치
Write-Host "[4/6] Python 의존성 설치 중..." -ForegroundColor Yellow
& .\venv\Scripts\Activate.ps1
pip install --upgrade pip
pip install -r requirements.txt
if ($LASTEXITCODE -eq 0) {
    Write-Host "✓ Python 의존성 설치 완료" -ForegroundColor Green
} else {
    Write-Host "✗ Python 의존성 설치 실패" -ForegroundColor Red
    exit 1
}

# 환경 변수 파일 생성
Write-Host "[5/6] 환경 변수 파일 설정 중..." -ForegroundColor Yellow
if (-not (Test-Path ".env")) {
    if (Test-Path ".env.example") {
        Copy-Item ".env.example" ".env"
        Write-Host "✓ .env 파일 생성 완료 (.env.example을 복사)" -ForegroundColor Green
        Write-Host "  .env 파일을 열어 필요한 값들을 수정하세요." -ForegroundColor Yellow
    } else {
        Write-Host "⚠ .env.example 파일이 없습니다." -ForegroundColor Yellow
    }
} else {
    Write-Host "✓ .env 파일이 이미 존재합니다." -ForegroundColor Green
}

# React 프론트엔드 의존성 설치
Write-Host "[6/6] React 프론트엔드 의존성 설치 중..." -ForegroundColor Yellow
Set-Location designbot
if (Test-Path "package.json") {
    npm install
    if ($LASTEXITCODE -eq 0) {
        Write-Host "✓ React 의존성 설치 완료" -ForegroundColor Green
    } else {
        Write-Host "✗ React 의존성 설치 실패" -ForegroundColor Red
        Set-Location ..
        exit 1
    }
} else {
    Write-Host "✗ package.json 파일을 찾을 수 없습니다." -ForegroundColor Red
    Set-Location ..
    exit 1
}
Set-Location ..

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "설치 완료!" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "다음 단계:" -ForegroundColor Yellow
Write-Host "1. .env 파일을 열어 환경 변수를 설정하세요" -ForegroundColor White
Write-Host "2. kick_tokens.json 파일을 생성하고 토큰을 추가하세요" -ForegroundColor White
Write-Host "3. 백엔드 실행: python CORRECT_2222_VIEWBOT.py" -ForegroundColor White
Write-Host "4. 프론트엔드 실행: cd designbot && npm run dev" -ForegroundColor White
Write-Host ""

