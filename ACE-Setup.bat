@echo off
setlocal
title ACE AI + ACEPLORER 60.0 Web Installer
echo Downloading latest ACE AI from GitHub...
set "TARGET=%LocalAppData%\ACE-AI"
if not exist "%TARGET%" mkdir "%TARGET%"
powershell -NoProfile -Command "[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12; Invoke-WebRequest -Uri '[https://github.com/AVL19/ace-ai/archive/refs/heads/main.zip](https://github.com/AVL19/ace-ai/archive/refs/heads/main.zip)' -OutFile '%TEMP%\ace-ai-main.zip'; Expand-Archive -Path '%TEMP%\ace-ai-main.zip' -DestinationPath '%TARGET%' -Force; Remove-Item '%TEMP%\ace-ai-main.zip' -Force"
if not exist "%TARGET%\ace-ai-main\install.bat" (
    echo [ERROR] Download failed. Check your internet connection.
    pause
    exit /b 1
)
call "%TARGET%\ace-ai-main\install.bat"
