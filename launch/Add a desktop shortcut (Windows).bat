@echo off
chcp 65001 >nul
rem Puts a shortcut named enfilade on the desktop, with the enfilade icon. Nothing is installed.
setlocal
set "HERE=%~dp0"
powershell -NoProfile -ExecutionPolicy Bypass -Command "$s=(New-Object -ComObject WScript.Shell).CreateShortcut([Environment]::GetFolderPath('Desktop')+'\enfilade.lnk'); $s.TargetPath='%HERE%Start enfilade (Windows).bat'; $s.WorkingDirectory='%HERE%'; $s.IconLocation='%HERE%enfilade.ico'; $s.WindowStyle=7; $s.Save()"
if errorlevel 1 (
  echo The shortcut could not be created. Your computer may not allow it.
  echo You can still start enfilade by double-clicking "Start enfilade (Windows).bat".
  echo.
  echo 無法建立捷徑，這台電腦可能不允許。直接雙擊「Start enfilade (Windows).bat」一樣可以啟動。
) else (
  echo A shortcut named enfilade is now on your desktop.
  echo 桌面上已經有一個叫 enfilade 的捷徑。
)
pause
