# Create or remove the Plauderkrake Start Menu shortcut.
# Called by post_install.bat (-Action create) and pre_uninstall.bat (-Action remove)
# with the installation prefix, as the Windows installer runs them.
param(
    [Parameter(Mandatory)][ValidateSet('create', 'remove')][string]$Action,
    [Parameter(Mandatory)][string]$Prefix
)
$ErrorActionPreference = 'Stop'

# The NSIS installer marks "Just Me" installations with a .nonadmin file;
# "All Users" installations get the shortcut in the shared Start Menu.
$folder = if (Test-Path (Join-Path $Prefix '.nonadmin')) { 'Programs' } else { 'CommonPrograms' }
$link = Join-Path ([Environment]::GetFolderPath($folder)) 'Plauderkrake.lnk'

if ($Action -eq 'remove') {
    Remove-Item -LiteralPath $link -ErrorAction SilentlyContinue
    exit 0
}

$shortcut = (New-Object -ComObject WScript.Shell).CreateShortcut($link)
$shortcut.TargetPath = Join-Path $Prefix 'Scripts\plauderkrake.exe'
$shortcut.WorkingDirectory = $Prefix
$shortcut.IconLocation = Join-Path $Prefix 'Lib\site-packages\plauderkrake\assets\icon.ico'
$shortcut.Description = 'Plauderkrake'
# The console window carries the log output; start it minimized.
$shortcut.WindowStyle = 7
$shortcut.Save()
