@echo off
rem Double-click launcher for _mcfunction_replace.py
chcp 65001 >nul
cd /d "%~dp0"

where python >nul 2>nul
if %errorlevel%==0 (
    python "_mcfunction_replace.py"
    goto :done
)

where py >nul 2>nul
if %errorlevel%==0 (
    py -3 "_mcfunction_replace.py"
    goto :done
)

set "PYEXE=%LOCALAPPDATA%\Programs\Python\Python312\python.exe"
if exist "%PYEXE%" (
    "%PYEXE%" "_mcfunction_replace.py"
    goto :done
)

echo [ERROR] Python 3 not found. Install it or add it to PATH.
pause
exit /b 1

:done