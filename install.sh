#!/usr/bin/env bash
set -euo pipefail

mkdir -p "$HOME/.local/bin" "$HOME/.config/ace"
cp -f ace "$HOME/.local/bin/ace"
cp -f aceplorer.py "$HOME/.config/ace/aceplorer.py"
chmod +x "$HOME/.local/bin/ace" "$HOME/.config/ace/aceplorer.py"

if [[ ":$PATH:" != *":$HOME/.local/bin:"* ]]; then
  SHELL_RC="$HOME/.bashrc"
  [[ "${SHELL:-}" == *"zsh"* ]] && SHELL_RC="$HOME/.zshrc"
  echo 'export PATH="$HOME/.local/bin:$PATH"' >> "$SHELL_RC"
  echo "Added ~/.local/bin to PATH in $SHELL_RC (restart terminal or run: source $SHELL_RC)"
fi

echo "✓ Installed ACE AI CLI and ACEPLORER 60.0. Run 'ace' to start."
