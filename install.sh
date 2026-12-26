#!/usr/bin/env bash
set -e
DEST="$HOME/.local/bin"
mkdir -p "$DEST"
curl -fsSL "[https://raw.githubusercontent.com/$](https://raw.githubusercontent.com/$){GH_REPO}/main/ace" -o "$DEST/ace"
chmod +x "$DEST/ace"
echo "✓ Installed ACE to $DEST/ace"
case ":$PATH:" in
  *":$DEST:"*) ;;
  *) echo "Add this to your shell profile: export PATH=\"$HOME/.local/bin:$PATH\"" ;;
esac
