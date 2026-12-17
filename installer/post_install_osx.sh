#!/bin/bash
# Install owi-test and its dependencies into the bundled Python,
# then create owi-test.app and link it into ~/Applications.
# Used by both the .sh and the .pkg installer; the .pkg runs it as root.
set -euo pipefail

"$PREFIX/bin/python" -m pip install --no-cache-dir "$PREFIX"/wheels/owi_test-*.whl

APP="$PREFIX/owi-test.app"
mkdir -p "$APP/Contents/MacOS"

# Apps started from Finder get neither the user's shell environment (API keys
# in env:... entries) nor Homebrew on PATH (Ollama), so start through a login shell.
cat > "$APP/Contents/MacOS/owi-test" <<EOF
#!/bin/sh
exec "\${SHELL:-/bin/zsh}" -l -i -c 'exec "$PREFIX/bin/owi-test"'
EOF
chmod +x "$APP/Contents/MacOS/owi-test"

cat > "$APP/Contents/Info.plist" <<EOF
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>CFBundleName</key><string>owi-test</string>
    <key>CFBundleDisplayName</key><string>owi-test</string>
    <key>CFBundleIdentifier</key><string>org.owi-test.app</string>
    <key>CFBundleVersion</key><string>${INSTALLER_VER:-0}</string>
    <key>CFBundleShortVersionString</key><string>${INSTALLER_VER:-0}</string>
    <key>CFBundlePackageType</key><string>APPL</string>
    <key>CFBundleExecutable</key><string>owi-test</string>
</dict>
</plist>
EOF

# Link the app into the installing user's ~/Applications.
USER_NAME="${USER:-$(id -un)}"
USER_HOME=$(dscl . -read "/Users/$USER_NAME" NFSHomeDirectory 2>/dev/null | awk '{print $2}')
USER_HOME="${USER_HOME:-$HOME}"
if mkdir -p "$USER_HOME/Applications" && ln -sfn "$APP" "$USER_HOME/Applications/owi-test.app"; then
    [ "$(id -u)" = 0 ] && chown -h "$USER_NAME" "$USER_HOME/Applications/owi-test.app" || true
fi

# Files written as root by the .pkg installer must belong to the user.
if [ "$(id -u)" = 0 ] && [ "$USER_NAME" != root ]; then
    chown -R "$USER_NAME" "$PREFIX"
fi
