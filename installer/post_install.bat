@echo off
rem Install plauderkrake and its dependencies into the bundled Python,
rem then add a Start Menu shortcut.

for %%W in ("%PREFIX%\wheels\plauderkrake-*.whl") do (
    "%PREFIX%\python.exe" -m pip install --no-cache-dir --no-warn-script-location "%%~W"
    if errorlevel 1 exit /b 1
)

rem The installer runs this script with a reduced PATH, so call PowerShell by its full path.
set "SYSROOT=%SystemRoot%"
if not defined SYSROOT set "SYSROOT=%WINDIR%"
if not defined SYSROOT set "SYSROOT=C:\Windows"
set "POWERSHELL=%SYSROOT%\System32\WindowsPowerShell\v1.0\powershell.exe"

"%POWERSHELL%" -NoProfile -ExecutionPolicy Bypass -File "%PREFIX%\start_menu.ps1" -Action create -Prefix "%PREFIX%"
rem PowerShell can fail with a negative exit code, which "if errorlevel 1" misses.
if not "%errorlevel%"=="0" exit /b 1
exit /b 0
