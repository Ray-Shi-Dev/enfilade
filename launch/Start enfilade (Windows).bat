@echo off
rem Opens the enfilade interface with a Python that is already on this computer.
rem Nothing is installed and nothing leaves this computer.
setlocal EnableExtensions
chcp 65001 >nul 2>nul
set "APP=%~dp0enfilade.pyz"
if not exist "%APP%" goto :noapp
set "PY="
set "TOO_OLD="

rem Every candidate is asked for its version before it is used, and always with arguments.
rem The "python.exe" that Windows puts in WindowsApps when no Python is installed only opens the
rem Microsoft Store: asked for its version it answers with an error, so it is passed over here,
rem while a real Python installed from the Store answers normally and is accepted.
call :trypy
for /f "delims=" %%P in ('where python 2^>nul') do call :trypath "%%P"
for /f "delims=" %%P in ('where python3 2^>nul') do call :trypath "%%P"
call :trypath "%USERPROFILE%\ladybug_tools\python\python.exe"
call :trypath "%ProgramFiles%\ladybug_tools\python\python.exe"
call :trypath "C:\ladybug_tools\python\python.exe"
for /d %%D in ("%USERPROFILE%\.rhinocode\py3*") do call :trypath "%%D\python.exe"
for /d %%D in ("%LOCALAPPDATA%\Programs\Python\Python3*") do call :trypath "%%D\python.exe"
for /d %%D in ("%ProgramFiles%\Python3*") do call :trypath "%%D\python.exe"
if not defined PY goto :nopython

%PY% "%APP%"
if errorlevel 1 (
  echo.
  echo enfilade stopped with an error. The lines above say why.
  echo enfilade 發生錯誤而停止，原因請看上面的訊息。
  pause
)
exit /b

:trypy
if defined PY exit /b
where py >nul 2>nul || exit /b
py -3 -c "import sys; sys.exit(0 if sys.version_info >= (3, 9) else 1)" >nul 2>nul
if not errorlevel 1 (set "PY=py -3") else (py -3 -c "0" >nul 2>nul && set "TOO_OLD=1")
exit /b

:trypath
if defined PY exit /b
if not exist "%~1" exit /b
"%~1" -c "import sys; sys.exit(0 if sys.version_info >= (3, 9) else 1)" >nul 2>nul
if not errorlevel 1 (set PY="%~1") else ("%~1" -c "0" >nul 2>nul && set "TOO_OLD=1")
exit /b

:noapp
echo enfilade.pyz must be in the same folder as this file. Unzip the whole download, then try again.
echo enfilade.pyz 必須和這個檔案放在同一個資料夾。請把下載的壓縮檔整個解壓縮後再試一次。
pause
exit /b 1

:nopython
echo.
if defined TOO_OLD (
  echo A Python was found on this computer, but it is older than 3.9.
  echo 這台電腦上有 Python，但版本比 3.9 舊。
) else (
  echo No working Python was found on this computer.
  echo 這台電腦上找不到可以用的 Python。
)
echo.
echo enfilade needs Python 3.9 or later. It does not install anything itself.
echo   - Ladybug Tools and Rhino 8 each bring one. If you have either, tell us: this launcher should have found it.
echo   - Otherwise ask IT for "Python 3" from python.org, or install "Python 3" from the Microsoft Store.
echo.
echo enfilade 需要 Python 3.9 以上的版本，它自己不會安裝任何東西。
echo   - Ladybug Tools 和 Rhino 8 都自帶 Python。如果你有裝其中一個卻看到這個訊息，請回報給我們。
echo   - 沒有的話，請 IT 安裝 python.org 的 Python 3，或從 Microsoft Store 安裝 Python 3。
echo.
pause
exit /b 1
