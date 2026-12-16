#!/usr/bin/env bash
set -e
echo "Downloading latest ACE AI from GitHub..."
TARGET="$HOME/.ace-ai"
mkdir -p "$TARGET"
curl -fSL "[https://github.com/AVL19/ace-ai/archive/refs/heads/main.zip](https://github.com/AVL19/ace-ai/archive/refs/heads/main.zip)" -o /tmp/ace-ai-main.zip
unzip -oq /tmp/ace-ai-main.zip -d "$TARGET"
rm -f /tmp/ace-ai-main.zip
bash "$TARGET/ace-ai-main/install.sh"
