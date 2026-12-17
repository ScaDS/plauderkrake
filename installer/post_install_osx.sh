#!/bin/bash
# Install plauderkrake and its dependencies into the bundled Python,
# then create Plauderkrake.app and link it into ~/Applications.
# Used by both the .sh and the .pkg installer; the .pkg runs it as root.
set -euo pipefail

"$PREFIX/bin/python" -m pip install --no-cache-dir "$PREFIX"/wheels/plauderkrake-*.whl

APP="$PREFIX/Plauderkrake.app"
mkdir -p "$APP/Contents/MacOS"

# Apps started from Finder get neither the user's shell environment (API keys
# in env:... entries) nor Homebrew on PATH (Ollama), so start through a login shell.
cat > "$APP/Contents/MacOS/plauderkrake" <<EOF
#!/bin/sh
exec "\${SHELL:-/bin/zsh}" -l -i -c 'exec "$PREFIX/bin/plauderkrake"'
EOF
chmod +x "$APP/Contents/MacOS/plauderkrake"

cat > "$APP/Contents/Info.plist" <<EOF
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>CFBundleName</key><string>Plauderkrake</string>
    <key>CFBundleDisplayName</key><string>Plauderkrake</string>
    <key>CFBundleIdentifier</key><string>org.plauderkrake.app</string>
    <key>CFBundleVersion</key><string>${INSTALLER_VER:-0}</string>
    <key>CFBundleShortVersionString</key><string>${INSTALLER_VER:-0}</string>
    <key>CFBundlePackageType</key><string>APPL</string>
    <key>CFBundleExecutable</key><string>plauderkrake</string>
</dict>
</plist>
EOF

# Link the app into the installing user's ~/Applications.
USER_NAME="${USER:-$(id -un)}"
USER_HOME=$(dscl . -read "/Users/$USER_NAME" NFSHomeDirectory 2>/dev/null | awk '{print $2}')
USER_HOME="${USER_HOME:-$HOME}"
if mkdir -p "$USER_HOME/Applications" && ln -sfn "$APP" "$USER_HOME/Applications/Plauderkrake.app"; then
    [ "$(id -u)" = 0 ] && chown -h "$USER_NAME" "$USER_HOME/Applications/Plauderkrake.app" || true
fi

# Files written as root by the .pkg installer must belong to the user.
if [ "$(id -u)" = 0 ] && [ "$USER_NAME" != root ]; then
    chown -R "$USER_NAME" "$PREFIX"
fi
