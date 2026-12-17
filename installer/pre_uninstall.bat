@echo off
rem Remove the Start Menu shortcut created by post_install.bat.
powershell -NoProfile -ExecutionPolicy Bypass -File "%PREFIX%\start_menu.ps1" -Action remove -Prefix "%PREFIX%"
exit /b 0
