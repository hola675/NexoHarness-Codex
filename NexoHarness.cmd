@echo off
setlocal EnableExtensions DisableDelayedExpansion
set "ROOT=%~dp0"
set "PYTHONUTF8=1"
set "PYTHONDONTWRITEBYTECODE=1"
set "PYEXE="
where python.exe >nul 2>nul
if not errorlevel 1 (
    python -c "import sys; sys.exit(0 if sys.version_info >= (3,11) else 1)" >nul 2>nul
    if not errorlevel 1 set "PYEXE=python"
)
if not defined PYEXE (
    where py.exe >nul 2>nul
    if not errorlevel 1 (
        py -3 -c "import sys; sys.exit(0 if sys.version_info >= (3,11) else 1)" >nul 2>nul
        if not errorlevel 1 set "PYEXE=py -3"
    )
)
if not defined PYEXE (
    echo Python 3.11 or newer is required. Install Python separately.
    if "%~1"=="" pause
    exit /b 1
)
if not "%~1"=="" goto arguments
%PYEXE% -I -B "%ROOT%tools\nexo-manager.py" menu
exit /b

:arguments
rem Only pass recognized literal actions and optional recovery confirmation.
if /i "%~1"=="panel" if "%~2"=="" (
    %PYEXE% -I -B "%ROOT%tools\nexo-manager.py" panel
    exit /b
)
if /i "%~1"=="doctor" if "%~2"=="" (
    %PYEXE% -I -B "%ROOT%tools\nexo-manager.py" doctor
    exit /b
)
set "ACTION="
for %%A in (preview install status update-preview update resume rollback remove) do if /i "%~1"=="%%A" set "ACTION=%%A"
if not defined ACTION (
    echo Invalid action. See docs\installing.md.
    exit /b 2
)
if not "%~3"=="" exit /b 2
if "%~2"=="" (
    %PYEXE% "%ROOT%tools\install-codex-global.py" %ACTION%
    exit /b
)
if /i not "%~2"=="--confirm-quiescent" exit /b 2
if not "%ACTION%"=="resume" if not "%ACTION%"=="rollback" exit /b 2
%PYEXE% "%ROOT%tools\install-codex-global.py" %ACTION% --confirm-quiescent
exit /b

:finish
set "RESULT=%ERRORLEVEL%"
echo.
pause
exit /b %RESULT%
