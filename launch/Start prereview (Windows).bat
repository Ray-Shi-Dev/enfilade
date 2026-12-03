@echo off
rem Opens the prereview interface with a Python that is already on this computer.
rem Nothing is installed and nothing leaves this computer.
setlocal
set "APP=%~dp0prereview.pyz"
if not exist "%APP%" (echo prereview.pyz must be in the same folder as this file. & pause & exit /b 1)
where py >nul 2>nul && (py -3 "%APP%" & exit /b)
where python >nul 2>nul && (python "%APP%" & exit /b)
if exist "%USERPROFILE%\ladybug_tools\python\python.exe" ("%USERPROFILE%\ladybug_tools\python\python.exe" "%APP%" & exit /b)
for /d %%D in ("%USERPROFILE%\.rhinocode\py3*") do if exist "%%D\python.exe" ("%%D\python.exe" "%APP%" & exit /b)
echo No Python 3.9 or later was found on this computer.
echo prereview needs one. Ladybug Tools and Rhino 8 each bring one; otherwise ask IT for Python from python.org.
pause
