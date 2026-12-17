@echo off
rem Remove the Start Menu shortcut created by post_install.bat.
powershell -NoProfile -ExecutionPolicy Bypass -Command ^
  "Remove-Item -ErrorAction SilentlyContinue ([Environment]::GetFolderPath('Programs') + '\Plauderkrake.lnk')"
exit /b 0
