"""Exercise the decision-record checker through its command-line interface."""

import json
import subprocess
import sys
from pathlib import Path

import pytest

_REPOSITORY = Path(__file__).resolve().parents[3]
_SKILL = _REPOSITORY / "skills" / "writing" / "decision-records"
_SCRIPT = _SKILL / "scripts" / "check_decision_record.py"

_VALID = """# Widget Decisions

Why widgets/ is the way it is.

## Storage

- **Keep one file per area** (approved, 2026-11-13): it is the file opened
  when changing the area.
  - Replaces: Numbered files (default, 2026-11-01), chosen because it was
    familiar
  - Rejected: One file per decision, because the reasoning would be spread out
  - Evidence: 3 of 3 runs kept the note (2026-11-13)
- **Ignore the folder** (default): nobody confirmed it.

## Known Gaps

- No trial with the finished skill

## Open Questions

- [ ] Should records be committed? (decided by: user)
- [x] Is paused work in scope? (decided by: user)

## Sources

- plans/widget.md, see [the plan](plan.md)
"""


def _run(tmp_path: Path, text: str) -> list[dict[str, object]]:
    (tmp_path / "plan.md").write_text("plan\n", encoding="utf-8")
    record = tmp_path / "record.md"
    record.write_text(text, encoding="utf-8")
    result = subprocess.run(
        [sys.executable, str(_SCRIPT), "--json", str(record)],
        capture_output=True,
        text=True,
        check=False,
    )
    findings = json.loads(result.stdout)
    assert result.returncode == (1 if findings else 0)
    return findings


def test_valid_record_has_no_findings(tmp_path: Path) -> None:
    assert _run(tmp_path, _VALID) == []


@pytest.mark.parametrize(
    ("old", "new", "rule", "line"),
    [
        ("# Widget Decisions", "# Widgets", "title", 1),
        ("(approved, 2026-11-13)", "(accepted, 2026-11-13)", "status", 7),
        ("(approved, 2026-11-13)", "(approved, 2026-13-45)", "date", 7),
        ("(approved, 2026-11-13)", "(approved, 2026-1-3)", "date", 7),
        ("(default, 2026-11-01)", "(2026-11-01)", "status", 9),
        ("  - Rejected:", "  - Because:", "detail-label", 11),
        (
            "- **Ignore the folder** (default)",
            "- Ignore the folder",
            "decision-format",
            13,
        ),
        ("(decided by: user)\n- [x]", "\n- [x]", "open-question", 21),
        ("[the plan](plan.md)", "[the plan](gone.md)", "link", 26),
        ("- No trial with the finished skill", "- QUESTION", "placeholder", 17),
        ("- plans/widget.md, see [the plan](plan.md)\n", "", "empty-section", 1),
    ],
)
def test_fault_is_reported_at_its_line(
    tmp_path: Path, old: str, new: str, rule: str, line: int
) -> None:
    assert old in _VALID
    findings = _run(tmp_path, _VALID.replace(old, new))
    assert (rule, line) in [(f["rule"], f["line"]) for f in findings]


def test_missing_sources_and_topics(tmp_path: Path) -> None:
    findings = _run(tmp_path, "# A Decisions\n\n## Known Gaps\n\n- none yet\n")
    assert {f["rule"] for f in findings} == {"topic", "sources"}


def test_template_is_flagged_as_unfilled() -> None:
    template = _SKILL / "assets" / "decision-record-template.md"
    result = subprocess.run(
        [sys.executable, str(_SCRIPT), str(template)],
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 1
    assert "1: placeholder: unfilled placeholder AREA-NAME" in result.stdout
    assert "placeholder DECIDER" in result.stdout


def test_checker_does_not_modify_record(tmp_path: Path) -> None:
    _run(tmp_path, _VALID + "\nTOPIC\n")
    assert (tmp_path / "record.md").read_text(encoding="utf-8") == _VALID + "\nTOPIC\n"
