@echo off
setlocal
title Uninstall ACE AI
echo Removing ACE AI shortcuts, PATH entry, and config...
set "INSTALL_DIR=%~dp0"
if "%INSTALL_DIR:~-1%"=="\" set "INSTALL_DIR=%INSTALL_DIR:~0,-1%"
powershell -NoProfile -Command "$d = [Environment]::GetFolderPath('Desktop') + '\ACE AI.lnk'; if (Test-Path $d) { Remove-Item $d -Force }; $p = [Environment]::GetEnvironmentVariable('Path','User'); if ($p) { $clean = ($p -split ';' | Where-Object { $_ -and $_ -ne '%INSTALL_DIR%' }) -join ';'; [Environment]::SetEnvironmentVariable('Path', $clean, 'User') }"
if exist "%USERPROFILE%\.config\ace" rmdir /s /q "%USERPROFILE%\.config\ace"
echo.
echo ✓ ACE AI uninstalled cleanly. You can now delete this folder.
pause
