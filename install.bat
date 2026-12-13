@echo off
setlocal EnableDelayedExpansion
title ACE AI + ACEPLORER 60.0 Installer
echo ==========================================
echo   Installing ACE AI + ACEPLORER 60.0
echo ==========================================
echo.

set "PY_CMD=python"
python -c "import sys; assert sys.version_info >= (3, 10)" >nul 2>&1
if errorlevel 1 (
    py -3 -c "import sys; assert sys.version_info >= (3, 10)" >nul 2>&1
    if not errorlevel 1 (
        set "PY_CMD=py -3"
    ) else (
        echo [1/3] Python 3.10+ not found. Downloading and installing Python 3.13...
        where winget >nul 2>&1
        if not errorlevel 1 (
            winget install -e --id Python.Python.3.13 --silent --accept-package-agreements --accept-source-agreements
        )
        python -c "import sys; assert sys.version_info >= (3, 10)" >nul 2>&1
        if errorlevel 1 (
            set "PY_URL=https://www.python.org/ftp/python/3.13.11/python-3.13.11-amd64.exe"
            if /I "%PROCESSOR_ARCHITECTURE%"=="ARM64" set "PY_URL=https://www.python.org/ftp/python/3.13.11/python-3.13.11-arm64.exe"
            set "PY_INST=%TEMP%\python-3.13.11-installer.exe"
            powershell -NoProfile -Command "[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12; Invoke-WebRequest -Uri '!PY_URL!' -OutFile '!PY_INST!'"
            if not exist "!PY_INST!" (
                echo [ERROR] Failed to download Python installer. Check your internet connection.
                pause
                exit /b 1
            )
            echo Running silent Python setup...
            start /wait "" "!PY_INST!" /quiet InstallAllUsers=0 PrependPath=1 Include_pip=1 Include_test=0
            del "!PY_INST!" >nul 2>&1
        )
        for /f "usebackq tokens=*" %%P in (`powershell -NoProfile -Command "[Environment]::GetEnvironmentVariable('Path','User') + ';' + [Environment]::GetEnvironmentVariable('Path','Machine')"`) do set "PATH=%%P;%PATH%"
        python -c "import sys; assert sys.version_info >= (3, 10)" >nul 2>&1
        if errorlevel 1 (
            if exist "%LocalAppData%\Programs\Python\Python313\python.exe" (
                set "PY_CMD=%LocalAppData%\Programs\Python\Python313\python.exe"
            ) else (
                echo [ERROR] Python installed, but PATH has not refreshed yet. Close this window and double-click install.bat once more.
                pause
                exit /b 1
            )
        )
    )
) else (
    echo [1/3] Python 3.10+ already installed.
)

echo.
echo [2/3] Installing PyQt6 and PyQt6-WebEngine...
%PY_CMD% -m pip install --upgrade pip
%PY_CMD% -m pip install PyQt6 PyQt6-WebEngine
if errorlevel 1 (
    echo [ERROR] Failed to install PyQt6 dependencies.
    pause
    exit /b 1
)

echo.
echo [3/3] Adding ACE folder to User PATH...
set "INSTALL_DIR=%~dp0"
if "%INSTALL_DIR:~-1%"=="\" set "INSTALL_DIR=%INSTALL_DIR:~0,-1%"
powershell -NoProfile -Command "$p = [Environment]::GetEnvironmentVariable('Path','User'); if ($p -notlike '*%INSTALL_DIR%*') { [Environment]::SetEnvironmentVariable('Path', ($p.TrimEnd(';') + ';%INSTALL_DIR%'), 'User') }"

echo.
echo ==========================================
echo   Done! Open a new terminal and run: ace
echo ==========================================
pause
