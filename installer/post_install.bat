@echo off
rem Install plauderkrake and its dependencies into the bundled Python,
rem then add a Start Menu shortcut.

for %%W in ("%PREFIX%\wheels\plauderkrake-*.whl") do (
    "%PREFIX%\python.exe" -m pip install --no-cache-dir --no-warn-script-location "%%~W"
    if errorlevel 1 exit /b 1
)

powershell -NoProfile -ExecutionPolicy Bypass -File "%PREFIX%\start_menu.ps1" -Action create -Prefix "%PREFIX%"
if errorlevel 1 exit /b 1
exit /b 0
