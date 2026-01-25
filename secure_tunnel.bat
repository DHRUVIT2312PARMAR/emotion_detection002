@echo off
title Emotion Detector - Secure Bridge
echo ============================================================
echo   REMOTE PHONE ACCESS SETUP (Secure Tunnel)
echo ============================================================
echo.
echo Modern browsers require HTTPS to access the phone camera.
echo This script will help you get a secure link for your phone.
echo.

:: Refresh localtunnel installation check
node -v >node_check.txt 2>&1
if %errorlevel% neq 0 (
    echo [!] Node.js is not found. Please install Node.js from https://nodejs.org/
    pause
    exit /b
)
del node_check.txt

echo [1/2] Launching Secure Tunnel for Frontend...
echo.
echo IMPORTANT: Once the URL appears (e.g., https://xxxx.loca.lt),
echo open it on your phone and click "Click to Continue" if prompted.
echo.

:: Using npx so they don't have to global install
start cmd /k "npx localtunnel --port 3000"

echo [2/2] System Bridge Active.
echo.
echo ============================================================
echo   QUICK CHECKLIST:
echo ============================================================
echo 1. Is 'npm run dev' still running?
echo 2. Is 'python api_backend.py' still running?
echo 3. Did you open the HTTPS link on your phone?
echo ============================================================
echo.
pause
