#!/usr/bin/env python3
"""Sync master ~/ace-ai code and CI workflow into ~/ace-lite and local ~/.local/bin."""
import ast
import os
import py_compile
import shutil
import tempfile
from pathlib import Path

FULL_DIR = Path.home() / "ace-ai"
LITE_DIR = Path.home() / "ace-lite"
LOCAL_BIN = Path.home() / ".local" / "bin"
CFG_DIR = Path.home() / ".config" / "ace"

def make_lite_source(full_src: str) -> str:
    out = []
    in_upgrade = False
    for line in full_src.splitlines():
        if line.startswith("def upgrade_lite_to_full("):
            in_upgrade = True
        elif in_upgrade and line and not line[0].isspace():
            in_upgrade = False
        if not in_upgrade:
            line = line.replace('_ACE_EDITION = "full"', '_ACE_EDITION = "lite"')
            line = line.replace('repo_kind="full"', 'repo_kind="lite"')
            line = line.replace('run_self_update_v603("full")', 'run_self_update_v603("lite")')
            line = line.replace('"AVL19/ace-ai"', '"AVL19/ace-lite-"')
            line = line.replace("AVL19/ace-ai/main", "AVL19/ace-lite-/main")
        out.append(line)
    return "\n".join(out) + "\n"

def main() -> None:
    full_src = (FULL_DIR / "ace").read_text(encoding="utf-8")
    ast.parse(full_src)

    if LITE_DIR.exists():
        lite_src = make_lite_source(full_src)
        ast.parse(lite_src)
        lite_ace = LITE_DIR / "ace"
        lite_ace.write_text(lite_src, encoding="utf-8")
        os.chmod(lite_ace, 0o755)
        with tempfile.NamedTemporaryFile(suffix=".pyc") as tmp_pyc:
            py_compile.compile(str(lite_ace), cfile=tmp_pyc.name, doraise=True)
        for shared in ("version.json", ".gitignore", "LICENSE"):
            src_file = FULL_DIR / shared
            if src_file.exists():
                shutil.copy2(src_file, LITE_DIR / shared)
        src_ci = FULL_DIR / ".github" / "workflows" / "check.yml"
        if src_ci.exists():
            dst_ci = LITE_DIR / ".github" / "workflows" / "check.yml"
            dst_ci.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src_ci, dst_ci)
        print("✓ Synced ~/ace-ai -> ~/ace-lite (ace, version.json, .gitignore, LICENSE, CI workflow)")

    LOCAL_BIN.mkdir(parents=True, exist_ok=True)
    CFG_DIR.mkdir(parents=True, exist_ok=True)
    for fname in ("ace", "version.json"):
        if (FULL_DIR / fname).resolve() != (LOCAL_BIN / fname).resolve():
                shutil.copy2(FULL_DIR / fname, LOCAL_BIN / fname)
        shutil.copy2(FULL_DIR / fname, CFG_DIR / fname)
    if (FULL_DIR / "aceplorer.py").exists():
        shutil.copy2(FULL_DIR / "aceplorer.py", CFG_DIR / "aceplorer.py")
    os.chmod(LOCAL_BIN / "ace", 0o755)
    print("✓ Synced ~/.local/bin/ace and ~/.config/ace/")

if __name__ == "__main__":
    main()
