#!/bin/sh
# Install plauderkrake and its dependencies into the bundled Python,
# then add an entry to the desktop's application menu.
set -e

# pywebview needs a GUI toolkit on Linux; Qt comes as pip wheels.
# PySide6 (LGPL) is used instead of PyQt6 (GPL).
# The CPU build of torch avoids several GB of CUDA libraries.
"$PREFIX/bin/python" -m pip install --no-cache-dir \
    --extra-index-url https://download.pytorch.org/whl/cpu \
    "$PREFIX"/wheels/plauderkrake-*.whl "pywebview[pyside6]"

ICON=$(ls "$PREFIX"/lib/python3*/site-packages/plauderkrake/assets/icon.ico 2>/dev/null | head -n 1)
APPS="${XDG_DATA_HOME:-$HOME/.local/share}/applications"
mkdir -p "$APPS"
cat > "$APPS/plauderkrake.desktop" <<EOF
[Desktop Entry]
Type=Application
Name=Plauderkrake
Comment=Open WebUI with configurable LLM backends
Exec="$PREFIX/bin/plauderkrake"
Icon=$ICON
Terminal=false
Categories=Network;Chat;
EOF
