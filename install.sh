#!/usr/bin/env bash
set -e
DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
mkdir -p "$HOME/.local/bin" "$HOME/.config/ace"
cp "$DIR/ace" "$HOME/.local/bin/ace"
cp "$DIR/aceplorer.py" "$HOME/.config/ace/aceplorer.py"
cp "$DIR/aceplorer.py" "$HOME/.local/bin/aceplorer.py"
chmod +x "$HOME/.local/bin/ace" "$HOME/.config/ace/aceplorer.py" "$HOME/.local/bin/aceplorer.py"

if [[ "$(uname)" == "Darwin" ]]; then
  python3 -m pip install --upgrade pip
  python3 -m pip install PyQt6 PyQt6-WebEngine
else
  sudo apt update && sudo apt install -y python3-pyqt6 python3-pyqt6.qtwebengine || python3 -m pip install PyQt6 PyQt6-WebEngine
fi

echo "Done! Ensure ~/.local/bin is in your PATH, then run: ace"
