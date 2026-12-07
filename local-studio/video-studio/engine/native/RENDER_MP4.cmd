@echo off
setlocal
chcp 65001 >nul
set PYTHONUTF8=1
cd /d "%~dp0"
where py >nul 2>&1
if errorlevel 1 goto usepython
py -3 render_preview.py %*
goto done
:usepython
where python >nul 2>&1
if errorlevel 1 goto nopython
python render_preview.py %*
goto done
:nopython
echo ERROR: Python 3.8+ is required.
set RC=1
goto finish
:done
set RC=%ERRORLEVEL%
:finish
echo Exit code: %RC%
pause
exit /b %RC%
