@echo off
chcp 65001 >nul
cd /d "%~dp0"
title 쌍둥이1 - Kick 뷰봇 서버

cls
echo ========================================
echo 쌍둥이1 - Kick 뷰봇 서버 시작
echo ========================================
echo.

if not exist "venv" (
    echo [1/3] 가상환경 생성 중...
    python -m venv venv
    if errorlevel 1 (
        echo ❌ 가상환경 생성 실패
        pause
        exit /b 1
    )
    echo ✅ 가상환경 생성 완료
)

echo [2/3] 가상환경 활성화 중...
call venv\Scripts\activate.bat
if errorlevel 1 (
    echo ❌ 가상환경 활성화 실패
    pause
    exit /b 1
)

echo [3/3] 패키지 확인 중...
pip install -q -r requirements.txt >nul 2>&1

echo.
echo ========================================
echo ✅ 서버 시작 중...
echo ========================================
echo.
echo 📱 브라우저에서 http://localhost:5001 접속
echo.
echo 종료하려면 이 창을 닫거나 Ctrl+C를 누르세요
echo ========================================
echo.

python app.py

if errorlevel 1 (
    echo.
    echo ❌ 서버 실행 오류 발생
    pause
)
