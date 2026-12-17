@echo off
rem Install owi-test and its dependencies into the bundled Python,
rem then add a Start Menu shortcut.

for %%W in ("%PREFIX%\wheels\owi_test-*.whl") do (
    "%PREFIX%\python.exe" -m pip install --no-cache-dir --no-warn-script-location "%%~W"
    if errorlevel 1 exit /b 1
)

rem The console window carries the log output; the shortcut starts it minimized.
powershell -NoProfile -ExecutionPolicy Bypass -Command ^
  "$s = (New-Object -ComObject WScript.Shell).CreateShortcut([Environment]::GetFolderPath('Programs') + '\owi-test.lnk');" ^
  "$s.TargetPath = '%PREFIX%\Scripts\owi-test.exe';" ^
  "$s.IconLocation = '%PREFIX%\Lib\site-packages\owi_test\assets\icon.ico';" ^
  "$s.WindowStyle = 7;" ^
  "$s.Save()"
exit /b 0
