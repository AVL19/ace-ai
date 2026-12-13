@echo off
where python >nul 2>&1
if %errorlevel%==0 (
    python "%~dp0ace" %*
) else (
    py -3 "%~dp0ace" %*
)
