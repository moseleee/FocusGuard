@echo off
rem ============================================================
rem  Build FocusGuard.exe from source. ASCII-only on purpose.
rem  Optional: create a dedicated build env first
rem      python -m venv .venv-build
rem      .venv-build\Scripts\python -m pip install pyinstaller pillow
rem  This script never installs anything by itself.
rem ============================================================
setlocal
cd /d "%~dp0"

set "APP=focus_guard.py"
if not exist "%APP%" goto NOAPP

rem --- pick an interpreter: project build env first, then PATH ---
set "PY="
if exist ".venv-build\Scripts\python.exe" set "PY=.venv-build\Scripts\python.exe"
if not defined PY if exist ".venv\Scripts\python.exe" set "PY=.venv\Scripts\python.exe"
if not defined PY call :FIND python.exe PY
if not defined PY goto NOPY

"%PY%" -c "import PyInstaller" >nul 2>nul
if errorlevel 1 goto NODEPS

rem --- keep the in-app manuals in sync with the HTML sources ---
if exist "tools\build_guide_en.py" (
  "%PY%" tools\build_guide_en.py
  if errorlevel 1 goto FAIL
)
if exist "tools\sync_manual.py" (
  "%PY%" tools\sync_manual.py
  if errorlevel 1 goto FAIL
)

"%PY%" -m PyInstaller --noconfirm --clean --onefile --windowed --name FocusGuard --icon focus_guard.ico --add-data "assets/banner.png;assets" --add-data "assets/tomato_badge.png;assets" --add-data "assets/backgrounds;assets/backgrounds" --hidden-import manual --hidden-import manual_en --hidden-import i18n --hidden-import PIL.Image --hidden-import PIL.ImageTk --hidden-import PIL._tkinter_finder "%APP%"
if errorlevel 1 goto FAIL
copy /y "dist\FocusGuard.exe" "FocusGuard.exe" >nul
if errorlevel 1 goto FAIL

echo.
echo  [OK] FocusGuard.exe rebuilt successfully.
echo.
pause
exit /b 0

:NOAPP
echo.
echo  [ERROR] %APP% not found in this folder.
echo.
pause
exit /b 1

:NOPY
echo.
echo  [ERROR] No Python interpreter found.
echo  Install Python 3.10+ from python.org with "Add python.exe to PATH".
echo.
pause
exit /b 1

:NODEPS
echo.
echo  [ERROR] PyInstaller is not installed for:
echo  %PY%
echo.
echo  Run these two commands first:
echo      "%PY%" -m pip install pyinstaller pillow
echo.
pause
exit /b 1

:FAIL
echo.
echo  [ERROR] Build failed. See output above; FocusGuard.exe left unchanged.
echo.
pause
exit /b 1

rem --- helper: set variable %2 to the first non-Store match of %1 ---
:FIND
for /f "delims=" %%P in ('where %1 2^>nul') do (
  echo %%P | find /i "WindowsApps" >nul || set "%~2=%%P"
)
exit /b 0
