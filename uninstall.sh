#!/usr/bin/env bash
set -e
echo "Removing ACE AI binaries, Desktop shortcut, and config..."
rm -f "$HOME/.local/bin/ace" "$HOME/.local/bin/aceplorer.py"
rm -f "$HOME/Desktop/ACE AI.command" "$HOME/Desktop/ACE AI.desktop"
rm -rf "$HOME/.config/ace" "$HOME/.ace-lite" "$HOME/.ace-ai"
echo "✓ ACE AI uninstalled cleanly."
