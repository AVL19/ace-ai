@echo off
setlocal
title ACE AI + ACEPLORER 60.0 Installer
echo ==========================================
echo   Installing ACE AI + ACEPLORER 60.0
echo ==========================================
echo.
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python 3.10+ was not found in PATH.
    echo Install Python from https://www.python.org/downloads/ and check 'Add python.exe to PATH'.
    pause
    exit /b 1
)
echo [1/2] Installing PyQt6 and PyQt6-WebEngine...
python -m pip install --upgrade pip
python -m pip install PyQt6 PyQt6-WebEngine
if errorlevel 1 (
    echo [ERROR] Failed to install PyQt6 dependencies.
    pause
    exit /b 1
)
echo.
echo [2/2] Adding folder to User PATH...
set "INSTALL_DIR=%~dp0"
if "%INSTALL_DIR:~-1%"=="\" set "INSTALL_DIR=%INSTALL_DIR:~0,-1%"
powershell -NoProfile -Command "$p = [Environment]::GetEnvironmentVariable('Path','User'); if ($p -notlike '*%INSTALL_DIR%*') { [Environment]::SetEnvironmentVariable('Path', ($p.TrimEnd(';') + ';%INSTALL_DIR%'), 'User') }"
echo.
echo ==========================================
echo   Done! Open a new terminal and run: ace
echo ==========================================
pause
