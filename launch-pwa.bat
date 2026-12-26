@echo off
set "URL=https://avl19.github.io/ace-ai/"

:: Open directly in standalone app window if Chrome or Edge is installed
where msedge >nul 2>nul && (start "" msedge --app=%URL% & exit /b)
where chrome >nul 2>nul && (start "" chrome --app=%URL% & exit /b)

:: Fallback to default browser
start "" "%URL%"
