import importlib.machinery
import importlib.util
import py_compile
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
ACE_PATH = REPO / "ace"


def load_ace():
    loader = importlib.machinery.SourceFileLoader("ace_mod", str(ACE_PATH))
    spec = importlib.util.spec_from_loader("ace_mod", loader)
    mod = importlib.util.module_from_spec(spec)
    loader.exec_module(mod)
    return mod


def test_bytecode_compile():
    with tempfile.NamedTemporaryFile(suffix=".pyc") as tmp:
        py_compile.compile(str(ACE_PATH), cfile=tmp.name, doraise=True)


def test_builtin_safety_and_secret_hooks():
    mod = load_ace()
    ok, msg = mod._ace_run_hooks("PreToolUse", "run_shell", "rm -rf /")
    assert not ok and "destructive" in msg.lower(), f"Expected destructive block, got: {(ok, msg)}"

    ok, msg = mod._ace_run_hooks("PreToolUse", "run_shell", "echo sk-1234567890abcdefghij12345")
    assert not ok and "secret" in msg.lower(), f"Expected secret block, got: {(ok, msg)}"

    ok, msg = mod._ace_run_hooks("PreToolUse", "run_shell", "ls -la")
    assert ok, f"Expected safe command to pass, got: {(ok, msg)}"


def test_plan_write_regex():
    mod = load_ace()
    assert mod._ACE_PLAN_WRITE_RE.search("echo hi > /tmp/x")
    assert mod._ACE_PLAN_WRITE_RE.search("git push origin main")
    assert not mod._ACE_PLAN_WRITE_RE.search("git status -s")
    assert not mod._ACE_PLAN_WRITE_RE.search("ls -la")


def test_repo_map_and_confirm_guard():
    mod = load_ace()
    rmap = mod._ace_build_repo_map(str(REPO), max_files=10)
    assert "# Repo Map:" in rmap

    payload = {"messages": [{"role": "user", "content": "yes please"}]}
    assert mod._ace_is_followup_or_confirm_payload(payload) is True


def test_rotation_cooldowns():
    mod = load_ace()
    if hasattr(mod, "_ACE_MODEL_COOLDOWNS") and hasattr(mod, "_ace_call_with_autoswap"):
        mod._ACE_MODEL_COOLDOWNS.clear()
        calls = []

        def fail_429(label, value):
            calls.append(label)
            raise RuntimeError(f"HTTP 429 on {label}")

        try:
            mod._ace_call_with_autoswap(fail_429)
            assert False, "Expected RuntimeError on full exhaustion"
        except RuntimeError:
            assert len(calls) >= 2




def test_v6026_everyday_features():
    mod = load_ace()
    assert "Delete" in mod._ace_explain_shell_cmd("rm -f temp.txt")
    assert "busy" in mod._ace_friendly_error("HTTP 429 rate limit").lower()
    with tempfile.TemporaryDirectory() as td:
        tdir = Path(td)
        f = tdir / "note.txt"
        f.write_text("original", encoding="utf-8")
        mod._ace_undo_record_file(f, label="test edit", undo_dir=tdir / "undo")
        f.write_text("modified", encoding="utf-8")
        assert mod._ace_undo_last(undo_dir=tdir / "undo") is True
        assert f.read_text(encoding="utf-8") == "original"
        created = mod._ace_seed_default_skills(skills_dir=tdir / "skills")
        assert "email-polish" in created and "meeting-notes" in created


if __name__ == "__main__":
    for fn in (
        test_bytecode_compile,
        test_builtin_safety_and_secret_hooks,
        test_plan_write_regex,
        test_repo_map_and_confirm_guard,
        test_rotation_cooldowns,
        test_v6026_everyday_features,
    ):
        fn()
        print(f"PASS: {fn.__name__}")
    print("✓ All ACE smoke tests passed")
