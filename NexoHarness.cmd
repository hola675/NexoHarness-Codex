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
echo NexoHarness Global - Windows / Codex CLI + VS Code
echo Close Codex and VS Code before installing, updating or removing.
echo No administrator rights needed. Own runtime files managed; no MCP or hooks activated.
echo.
echo [P] Preview installation
echo [I] Preview and install
echo [S] Status
echo [U] Preview and update
echo [Q] Quit
choice /c PISUQ /n /m "Select: "
if errorlevel 5 exit /b 0
if errorlevel 4 goto update
if errorlevel 3 goto status
if errorlevel 2 goto install
if errorlevel 1 goto preview
exit /b 1

:preview
%PYEXE% "%ROOT%tools\install-codex-global.py" preview
goto finish

:status
%PYEXE% "%ROOT%tools\install-codex-global.py" status
goto finish

:install
%PYEXE% "%ROOT%tools\install-codex-global.py" preview
if errorlevel 1 goto finish
choice /c YN /n /m "Install in the current user profile? [Y/N] "
if errorlevel 2 exit /b 0
if not errorlevel 1 exit /b 1
%PYEXE% "%ROOT%tools\install-codex-global.py" install
goto finish

:update
%PYEXE% "%ROOT%tools\install-codex-global.py" update-preview
if errorlevel 1 goto finish
choice /c YN /n /m "Apply the proposed update? [Y/N] "
if errorlevel 2 exit /b 0
if not errorlevel 1 exit /b 1
%PYEXE% "%ROOT%tools\install-codex-global.py" update
goto finish

:arguments
rem Only pass recognized literal actions and optional recovery confirmation.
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
