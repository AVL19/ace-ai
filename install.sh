#!/usr/bin/env bash
set -e

APP_DIR="$HOME/.local/share/ace-ai"
BIN_DIR="$HOME/.local/bin"
DESKTOP_DIR="$HOME/.local/share/applications"

mkdir -p "$APP_DIR" "$BIN_DIR" "$DESKTOP_DIR"

# Download latest ACE directly (no admin/sudo needed)
curl -fsSL "https://raw.githubusercontent.com/AVL19/ace-ai/main/ace" -o "$APP_DIR/ace"
chmod +x "$APP_DIR/ace"
ln -sf "$APP_DIR/ace" "$BIN_DIR/ace"

# Add ~/.local/bin to PATH for this user if missing
if ! grep -q 'HOME/.local/bin' "$HOME/.bashrc" 2>/dev/null; then
  echo 'export PATH="$HOME/.local/bin:$PATH"' >> "$HOME/.bashrc"
fi

# Add clickable "ACE AI" entry to the Ubuntu app menu
cat > "$DESKTOP_DIR/ace-ai.desktop" << DESKTOP
[Desktop Entry]
Version=1.0
Type=Application
Name=ACE AI
Comment=Launch ACE AI Assistant
Exec=gnome-terminal -- "$BIN_DIR/ace"
Icon=utilities-terminal
Terminal=false
Categories=Development;Utility;
DESKTOP
chmod +x "$DESKTOP_DIR/ace-ai.desktop"

echo "✓ Installed ACE AI for $USER (no admin needed). Press Super and search 'ACE AI'."
