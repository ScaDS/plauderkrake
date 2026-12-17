@echo off
rem Remove the Start Menu shortcut created by post_install.bat.

rem The installer runs this script with a reduced PATH, so call PowerShell by its full path.
set "SYSROOT=%SystemRoot%"
if not defined SYSROOT set "SYSROOT=%WINDIR%"
if not defined SYSROOT set "SYSROOT=C:\Windows"
set "POWERSHELL=%SYSROOT%\System32\WindowsPowerShell\v1.0\powershell.exe"

"%POWERSHELL%" -NoProfile -ExecutionPolicy Bypass -File "%PREFIX%\start_menu.ps1" -Action remove -Prefix "%PREFIX%"
exit /b 0
