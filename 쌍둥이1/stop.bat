@echo off
chcp 65001 >nul
title 쌍둥이1 - 서버 종료

echo ========================================
echo 쌍둥이1 - 서버 종료 중...
echo ========================================
echo.

:: 포트 5001 사용 프로세스 찾기 및 종료
for /f "tokens=5" %%a in ('netstat -ano ^| findstr :5001 ^| findstr LISTENING') do (
    echo 프로세스 종료 중: PID %%a
    taskkill /F /PID %%a >nul 2>&1
)

:: Python 프로세스 중 app.py 실행 중인 것 종료
for /f "tokens=2" %%a in ('tasklist /FI "IMAGENAME eq python.exe" /FO CSV ^| findstr /V "INFO:"') do (
    wmic process where "ProcessId=%%a" get CommandLine 2>nul | findstr /i "app.py" >nul
    if not errorlevel 1 (
        echo Python 프로세스 종료 중...
        taskkill /F /PID %%a >nul 2>&1
    )
)

timeout /t 1 >nul

echo.
echo ✅ 서버 종료 완료
echo.
timeout /t 2 >nul
