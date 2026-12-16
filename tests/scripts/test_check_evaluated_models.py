"""Exercise the evaluated-models check through its command-line interface."""

import os
import subprocess
import sys
from pathlib import Path

_SCRIPT = Path(__file__).resolve().parents[2] / "scripts" / "check_evaluated_models.py"


def _write_skill(root, name, metadata=None):
    directory = root / "skills" / "category" / name
    directory.mkdir(parents=True)
    lines = ["---", f"name: {name}", "description:", "  A fabricated skill."]
    if metadata is not None:
        lines += ["metadata:", *(f"  {line}" for line in metadata)]
    lines += ["---", "", "# Body", ""]
    (directory / "SKILL.md").write_text("\n".join(lines), encoding="utf-8")


def _write_targets(root, text):
    path = root / "targets.txt"
    path.write_text(text, encoding="utf-8")
    return path


def _run(root, *arguments, github_actions=False):
    environment = {k: v for k, v in os.environ.items() if k != "GITHUB_ACTIONS"}
    if github_actions:
        environment["GITHUB_ACTIONS"] = "true"
    return subprocess.run(
        [
            sys.executable,
            str(_SCRIPT),
            "--root",
            str(root),
            "--targets",
            str(root / "targets.txt"),
            *arguments,
        ],
        capture_output=True,
        text=True,
        env=environment,
        check=False,
    )


def test_fully_evaluated_skill_is_not_reported(tmp_path):
    _write_targets(tmp_path, "model-a\nmodel-b\n")
    _write_skill(tmp_path, "full", ["evaluated-models: model-b model-a"])
    result = _run(tmp_path, "--strict")
    assert result.stdout == ""
    assert result.returncode == 0


def test_one_missing_model_is_reported_alone(tmp_path):
    _write_targets(tmp_path, "model-a\nmodel-b\n")
    _write_skill(tmp_path, "partial", ["evaluated-models: model-a"])
    result = _run(tmp_path)
    assert result.stdout == "partial: not evaluated on model-b\n"
    assert result.returncode == 0


def test_absent_metadata_reports_every_target(tmp_path):
    _write_targets(tmp_path, "model-a\nmodel-b\n")
    _write_skill(tmp_path, "bare")
    result = _run(tmp_path)
    assert result.stdout == "bare: not evaluated on model-a model-b\n"


def test_other_metadata_keys_do_not_count(tmp_path):
    _write_targets(tmp_path, "model-a\n")
    _write_skill(tmp_path, "other", ["evaluated-on: 2026-12-13", 'author: "x"'])
    assert _run(tmp_path).stdout == "other: not evaluated on model-a\n"


def test_strict_exit_codes(tmp_path):
    _write_targets(tmp_path, "model-a\n")
    _write_skill(tmp_path, "full", ["evaluated-models: model-a"])
    assert _run(tmp_path, "--strict").returncode == 0
    _write_skill(tmp_path, "bare")
    assert _run(tmp_path, "--strict").returncode == 1
    assert _run(tmp_path).returncode == 0


def test_comments_and_blank_lines_in_target_list_are_ignored(tmp_path):
    _write_targets(tmp_path, "# header\n\nmodel-a  # inline note\n   \n#model-z\n")
    _write_skill(tmp_path, "bare")
    assert _run(tmp_path).stdout == "bare: not evaluated on model-a\n"


def test_model_id_prefix_is_not_treated_as_evaluated(tmp_path):
    _write_targets(tmp_path, "gpt-6.2-sol\n")
    _write_skill(tmp_path, "mini", ["evaluated-models: gpt-6.2-sol-mini"])
    result = _run(tmp_path, "--strict")
    assert result.stdout == "mini: not evaluated on gpt-6.2-sol\n"
    assert result.returncode == 1


def test_github_actions_emits_warning_annotation(tmp_path):
    _write_targets(tmp_path, "model-a\n")
    _write_skill(tmp_path, "bare")
    result = _run(tmp_path, github_actions=True)
    expected = (
        "::warning file=skills/category/bare/SKILL.md::bare: not evaluated on model-a\n"
    )
    assert result.stdout == expected


def test_missing_or_empty_target_list_exits_2(tmp_path):
    _write_skill(tmp_path, "bare")
    missing = _run(tmp_path)
    assert missing.returncode == 2
    assert "targets.txt" in missing.stderr
    _write_targets(tmp_path, "# only a comment\n\n")
    empty = _run(tmp_path)
    assert empty.returncode == 2
    assert "no target models" in empty.stderr


def test_unparsable_frontmatter_exits_2(tmp_path):
    _write_targets(tmp_path, "model-a\n")
    _write_skill(tmp_path, "good", ["evaluated-models: model-a"])
    broken = tmp_path / "skills" / "category" / "broken"
    broken.mkdir()
    (broken / "SKILL.md").write_text("name: broken\n", encoding="utf-8")
    result = _run(tmp_path)
    assert result.returncode == 2
    assert "broken" in result.stderr
    assert result.stdout == ""


def test_unterminated_frontmatter_exits_2(tmp_path):
    _write_targets(tmp_path, "model-a\n")
    _write_skill(tmp_path, "good")
    broken = tmp_path / "skills" / "category" / "open"
    broken.mkdir()
    (broken / "SKILL.md").write_text("---\nname: open\n", encoding="utf-8")
    assert _run(tmp_path).returncode == 2
