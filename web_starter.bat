@echo off
title AI Exhibition System - Wireless Camera Launcher
setlocal

echo ============================================================
echo   CLEANING PREVIOUS SESSIONS...
echo ============================================================
taskkill /F /IM node.exe /T >nul 2>&1
taskkill /F /IM python.exe /T >nul 2>&1

echo.
echo ============================================================
echo   IP CAMERA CONFIGURATION
echo ============================================================
echo 1. Start "IP Webcam" app on your phone.
echo 2. Note the 'IPv4 Address' it shows (e.g., http://192.168.1.10:8080).
echo.
set /p CAMERA_INPUT="Enter IP Camera Address (or press Enter for default): "

if "%CAMERA_INPUT%"=="" (
    set IP_CAMERA_URL=http://192.168.1.10:8080/video
) else (
    :: Simple check for /video using find instead of findstr
    echo %CAMERA_INPUT% | find "/video" >nul
    if errorlevel 1 (
        set IP_CAMERA_URL=%CAMERA_INPUT%/video
    ) else (
        set IP_CAMERA_URL=%CAMERA_INPUT%
    )
)

:: Auto-detect Laptop IP (More robust version)
for /f "usebackq tokens=*" %%a in (`powershell -Command "Get-NetIPAddress -AddressFamily IPv4 | Where-Object { $_.IPAddress -notmatch '^127\.' -and $_.IPAddress -notmatch '^169\.' -and $_.IPAddress -notmatch '^192\.168\.56\.' } | Select-Object -ExpandProperty IPAddress | Select-Object -First 1"`) do set LAPTOP_IP=%%a
if "%LAPTOP_IP%"=="" set LAPTOP_IP=localhost

:: Network Diagnosis
echo.
echo [NETWORK DIAGNOSIS]
echo 1. Laptop IP Detected: %LAPTOP_IP%
echo 2. Pinging Camera (%IP_CAMERA_URL%)...
powershell -Command "$url = '%IP_CAMERA_URL%'.Split(':/')[3]; if($url -match '\d+\.\d+\.\d+\.\d+') { $ip = $url.Split(':')[0]; Write-Host '   Checking path to $ip...'; ping -n 1 -w 1000 $ip | Select-String 'TTL' } else { Write-Host '   Skipping ping (invalid IP format)' }"
echo.

echo ============================================================
echo   STARTING SYSTEM CORE
echo   IP Camera: %IP_CAMERA_URL%
echo   Dashboard: http://%LAPTOP_IP%:3000
echo ============================================================
echo.

:: Set Environment for Python and Next.js
set NEXT_PUBLIC_API_URL=http://%LAPTOP_IP%:8000
set NEXT_PUBLIC_API_BASE_URL=http://%LAPTOP_IP%:8000

:: Start AI Backend
start cmd /k "title AI BRAIN && echo Starting Python AI Engine... && python api_backend.py"

:: Clean and Start Dashboard
if exist "frontend\.next" rmdir /S /Q "frontend\.next"
cd frontend
start cmd /k "title AI DASHBOARD && echo Starting Exhibition Dashboard... && npm run dev -- -H 0.0.0.0"

echo.
echo ✓ System Online. 
echo Ensure phone and laptop are on the same Wi-Fi.
echo Close this window to STOP everything.
pause >nul
