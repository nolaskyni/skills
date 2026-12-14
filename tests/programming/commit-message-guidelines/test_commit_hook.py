"""Exercise the advisory hook through Git in an isolated repository."""

import os
import shutil
import subprocess
from pathlib import Path

import pytest

_SKILL = (
    Path(__file__).resolve().parents[3] / "skills/programming/commit-message-guidelines"
)


@pytest.mark.parametrize(
    ("message", "warning"),
    [
        ("fix: preserve zero", ""),
        ("fix: preserve zero\n\nFixes #41.", "Fixes: #41"),
        ("fix: preserve zero\n\nFixes: #41", ""),
        ("fix: preserve zero.", "summary-period"),
        ("bad header", "header-format"),
        ("fix(api): preserve zero", "header-scope"),
        ("fix(ui): preserve zero", ""),
        ("fix: preserve zero\n\nFixes: #1\nReferences: #1", "issue-conflict"),
        ("fix: preserve zero\n\nFixes: #1\nFixes: #1", "footer-duplicates"),
        ("feat!: change API", "breaking-marker"),
        ("fix: preserve zero\n\nFixse: #42", "footer-label"),
    ],
)
def test_commit_message_advice(tmp_path: Path, message: str, warning: str) -> None:
    home = tmp_path / "home with spaces"
    skill = home / ".agents/skills" / _SKILL.name
    shutil.copytree(_SKILL, skill)
    hooks = tmp_path / "hooks"
    hooks.mkdir()
    hook = hooks / "commit-msg"
    hook.symlink_to(skill / "scripts/commit-msg")
    path = tmp_path / "message with spaces"
    source = message + "\n\n# Editor instructions\n"
    path.write_text(source, encoding="utf-8")
    environment = dict(os.environ, HOME=str(home), GIT_CONFIG_NOSYSTEM="1")
    for key in ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE"):
        environment.pop(key, None)
    environment["UV_PYTHON_INSTALL_DIR"] = subprocess.check_output(
        ["uv", "python", "dir"], text=True
    ).strip()
    subprocess.run(["git", "init", "-q"], cwd=tmp_path, env=environment, check=True)
    (tmp_path / ".commit-scopes").write_text("ui\n", encoding="utf-8")
    result = subprocess.run(
        [
            "git",
            "-c",
            f"core.hooksPath={hooks}",
            "hook",
            "run",
            "commit-msg",
            "--",
            str(path),
        ],
        cwd=tmp_path,
        env=environment,
        capture_output=True,
        text=True,
        timeout=30,
        check=False,
    )
    assert result.returncode == 0, result.stderr
    assert path.read_text(encoding="utf-8") == source
    if warning:
        assert warning in result.stderr, result.stderr
    else:
        assert result.stderr == ""
