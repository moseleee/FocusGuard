@echo off
rem ============================================================
rem  Focus Guard - source launcher (runs the GUI, no build needed)
rem  ASCII-only content on purpose: cmd codepage safety.
rem  Prefers pythonw.exe so no console window appears.
rem ============================================================
setlocal
cd /d "%~dp0"

set "APP=focus_guard.py"
if not exist "%APP%" goto NOAPP

rem --- windowed interpreter first, Microsoft Store stubs skipped ---
set "PYW="
call :FIND pyw.exe PYW
if not defined PYW call :FIND pythonw.exe PYW
if defined PYW goto RUN

rem --- console fallback (a black window stays open) ---
set "PYC="
call :FIND python.exe PYC
if defined PYC goto RUNCON

echo.
echo  [ERROR] No Python interpreter found on PATH.
echo  Install Python 3.10+ from python.org with "Add python.exe to PATH",
echo  or just run FocusGuard.exe if the EXE is already built.
echo.
pause
exit /b 1

:NOAPP
echo.
echo  [ERROR] %APP% not found in this folder.
echo.
pause
exit /b 1

:RUN
if /i "%~1"=="--seconds" goto RUNSEC
start "" "%PYW%" "%APP%"
exit /b 0

:RUNSEC
start "" "%PYW%" "%APP%" --seconds "%~2"
exit /b 0

:RUNCON
echo  [WARN] pythonw.exe not available - a console window will stay open.
if /i "%~1"=="--seconds" goto RUNCONSEC
"%PYC%" -u "%APP%"
goto CONEND

:RUNCONSEC
"%PYC%" -u "%APP%" --seconds "%~2"

:CONEND
if errorlevel 1 echo  [ERROR] Focus Guard exited with an error.
echo.
echo  Focus Guard stopped. Press any key to close this window.
pause >nul
exit /b 0

rem --- helper: set variable %2 to the first non-Store match of %1 ---
:FIND
for /f "delims=" %%P in ('where %1 2^>nul') do (
  echo %%P | find /i "WindowsApps" >nul || set "%~2=%%P"
)
exit /b 0
