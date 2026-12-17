#!/bin/sh
# Install owi-test and its dependencies into the bundled Python,
# then add an entry to the desktop's application menu.
set -e

# pywebview needs a GUI toolkit on Linux; Qt comes as pip wheels.
# The CPU build of torch avoids several GB of CUDA libraries.
"$PREFIX/bin/python" -m pip install --no-cache-dir \
    --extra-index-url https://download.pytorch.org/whl/cpu \
    "$PREFIX"/wheels/owi_test-*.whl "pywebview[qt]"

ICON=$(ls "$PREFIX"/lib/python3*/site-packages/owi_test/assets/icon.ico 2>/dev/null | head -n 1)
APPS="${XDG_DATA_HOME:-$HOME/.local/share}/applications"
mkdir -p "$APPS"
cat > "$APPS/owi-test.desktop" <<EOF
[Desktop Entry]
Type=Application
Name=owi-test
Comment=Open WebUI with configurable LLM backends
Exec="$PREFIX/bin/owi-test"
Icon=$ICON
Terminal=false
Categories=Network;Chat;
EOF
