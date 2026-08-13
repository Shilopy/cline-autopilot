@echo off
setlocal
REM ============================================================
REM  Cline AutoPilot — installer for Windows
REM  Copies the portable template into the CURRENT project and
REM  starts the full AutoPilot cycle (8 steps, no questions).
REM
REM  Usage:  double-click install.bat  OR run from project root:
REM          install.bat
REM ============================================================

set "SCRIPT_DIR=%~dp0"
set "TEMPLATE_DIR=%SCRIPT_DIR%template"

echo.
echo  === Cline AutoPilot ===
echo  Copying template files into current directory...
echo.

xcopy /e /i /y "%TEMPLATE_DIR%\*" "." >nul
if errorlevel 1 (
    echo  [ERROR] Failed to copy template files.
    exit /b 1
)

echo  Template copied.
echo.
echo  Starting AutoPilot (8 steps, auto mode)...
echo.

python _autopilot\start.py --auto
if errorlevel 1 (
    echo.
    echo  [ERROR] AutoPilot finished with errors. See output above.
    echo  Make sure Python 3.10+ is installed:  python --version
    exit /b 1
)

echo.
echo  Done. Cline is now following the rules.
echo  See RULES_INDEX.md and NAPOMINALKA.md in your project root.
endlocal
