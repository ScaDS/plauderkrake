@echo off
rem Install plauderkrake and its dependencies into the bundled Python,
rem then add a Start Menu shortcut.

for %%W in ("%PREFIX%\wheels\plauderkrake-*.whl") do (
    "%PREFIX%\python.exe" -m pip install --no-cache-dir --no-warn-script-location "%%~W"
    if errorlevel 1 exit /b 1
)

rem The console window carries the log output; the shortcut starts it minimized.
powershell -NoProfile -ExecutionPolicy Bypass -Command ^
  "$s = (New-Object -ComObject WScript.Shell).CreateShortcut([Environment]::GetFolderPath('Programs') + '\Plauderkrake.lnk');" ^
  "$s.TargetPath = '%PREFIX%\Scripts\plauderkrake.exe';" ^
  "$s.IconLocation = '%PREFIX%\Lib\site-packages\plauderkrake\assets\icon.ico';" ^
  "$s.WindowStyle = 7;" ^
  "$s.Save()"
exit /b 0
