#!/usr/bin/env bash
set -e

DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
OS_NAME="$(uname -s)"
PY_BIN="python3"

has_valid_python() {
  command -v "$1" >/dev/null 2>&1 && "$1" -c 'import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)' >/dev/null 2>&1
}

echo "=========================================="
echo "  Installing ACE AI + ACEPLORER 60.0"
echo "=========================================="

if ! has_valid_python "$PY_BIN"; then
  echo "[1/4] Python 3.10+ not found. Installing Python 3.13..."
  if [[ "$OS_NAME" == "Darwin" ]]; then
    if command -v brew >/dev/null 2>&1; then
      brew install python@3.13
      PY_BIN="$(brew --prefix python@3.13)/bin/python3"
    else
      PKG_URL="https://www.python.org/ftp/python/3.13.11/python-3.13.11-macos11.pkg"
      PKG_TMP="/tmp/python-3.13.11-macos11.pkg"
      curl -fSL "$PKG_URL" -o "$PKG_TMP"
      sudo installer -pkg "$PKG_TMP" -target /
      rm -f "$PKG_TMP"
      PY_BIN="/Library/Frameworks/Python.framework/Versions/3.13/bin/python3"
    fi
  elif command -v apt-get >/dev/null 2>&1; then
    sudo apt-get update && sudo apt-get install -y python3 python3-pip python3-venv
  elif command -v dnf >/dev/null 2>&1; then
    sudo dnf install -y python3 python3-pip
  elif command -v pacman >/dev/null 2>&1; then
    sudo pacman -Sy --noconfirm python python-pip
  elif command -v zypper >/dev/null 2>&1; then
    sudo zypper install -y python3 python3-pip
  else
    echo "[ERROR] Unsupported package manager. Please install Python 3.10+ manually."
    exit 1
  fi
else
  echo "[1/4] Python 3.10+ already installed."
fi

echo "[2/4] Installing PyQt6 and PyQt6-WebEngine..."
if [[ "$OS_NAME" == "Darwin" ]]; then
  "$PY_BIN" -m pip install --upgrade pip
  "$PY_BIN" -m pip install PyQt6 PyQt6-WebEngine
else
  if command -v apt-get >/dev/null 2>&1; then
    sudo apt-get update && sudo apt-get install -y python3-pyqt6 python3-pyqt6.qtwebengine || "$PY_BIN" -m pip install --user --break-system-packages PyQt6 PyQt6-WebEngine
  else
    "$PY_BIN" -m pip install --user --break-system-packages PyQt6 PyQt6-WebEngine || "$PY_BIN" -m pip install --user PyQt6 PyQt6-WebEngine
  fi
fi

echo "[3/4] Installing ace and aceplorer.py to ~/.local/bin..."
mkdir -p "$HOME/.local/bin" "$HOME/.config/ace"
cp "$DIR/ace" "$HOME/.local/bin/ace"
cp "$DIR/aceplorer.py" "$HOME/.config/ace/aceplorer.py"
cp "$DIR/aceplorer.py" "$HOME/.local/bin/aceplorer.py"
chmod +x "$HOME/.local/bin/ace" "$HOME/.config/ace/aceplorer.py" "$HOME/.local/bin/aceplorer.py"

for RC in "$HOME/.zshrc" "$HOME/.bashrc"; do
  if [[ -f "$RC" ]] && ! grep -q '\.local/bin' "$RC"; then
    echo 'export PATH="$HOME/.local/bin:$PATH"' >> "$RC"
  fi
done

echo "[4/4] Creating Desktop shortcut..."
if [[ -d "$HOME/Desktop" ]]; then
  if [[ "$OS_NAME" == "Darwin" ]]; then
    cat > "$HOME/Desktop/ACE AI.command" << 'CMD'
#!/usr/bin/env bash
exec "$HOME/.local/bin/ace"
CMD
    chmod +x "$HOME/Desktop/ACE AI.command"
  else
    cat > "$HOME/Desktop/ACE AI.desktop" << DESK
[Desktop Entry]
Type=Application
Name=ACE AI
Comment=Launch ACE AI + ACEPLORER 60.0
Exec=$HOME/.local/bin/ace
Terminal=true
Categories=Utility;
DESK
    chmod +x "$HOME/Desktop/ACE AI.desktop"
  fi
fi

echo "=========================================="
echo "  Installation complete!"
echo "  An 'ACE AI' launcher is on your Desktop."
echo "=========================================="
read -r -p "Do you want to open ACE AI now? [Y/n]: " LAUNCH
if [[ ! "$LAUNCH" =~ ^[Nn]$ ]]; then
  exec "$HOME/.local/bin/ace"
fi
