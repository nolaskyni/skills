# /// script
# requires-python = "==3.14.*"
# ///
"""Report structural problems in a decision record without modifying it."""

import argparse
import datetime
import json
import re
import sys
from pathlib import Path
from typing import NamedTuple

_STATUSES = ("approved", "default")
_PLACEHOLDERS = (
    "AREA-NAME",
    "PATH-TO-THE-WORK",
    "TOPIC",
    "DECISION",
    "STATUS",
    "YYYY-MM-DD",
    "REASON",
    "EARLIER-DECISION",
    "EARLIER-REASON",
    "ALTERNATIVE",
    "WHY-REJECTED",
    "TEST-RESULT",
    "HOW-TESTS-WERE-RUN",
    "TEST-AND-RESULT",
    "BASELINE-RESULT",
    "UNTESTED-OR-UNVERIFIED-ITEM",
    "QUESTION",
    "DECIDER",
    "PLAN-COMMIT-OR-CONVERSATION",
)
_PLACEHOLDER_PATTERN = re.compile(
    r"(?<![A-Za-z0-9-])(?:"
    + "|".join(map(re.escape, _PLACEHOLDERS))
    + r")(?![A-Za-z0-9-])"
)
_FIXED_SECTIONS = ("Tests", "Known Gaps", "Open Questions", "Sources")
_DECISION_PATTERN = re.compile(
    r"^- \*\*.+\*\* \((?P<status>[a-z]+)(?:, (?P<date>[0-9-]+))?\): \S"
)
_DETAIL_PATTERN = re.compile(r"^  - (?P<label>[A-Za-z]+): \S")
_EARLIER_PATTERN = re.compile(r"\((?P<status>[a-z]+)(?:, (?P<date>[0-9-]+))?\)")
_QUESTION_PATTERN = re.compile(r"^- \[[ x]\] .+ \(decided by: .+\)$")
_LINK_PATTERN = re.compile(r"(?<!!)\[[^\]]*\]\((?P<target>[^)\s]+)\)")


class Finding(NamedTuple):
    """Identify a violated rule, its line number, and the problem."""

    rule: str
    line: int
    message: str


def check(path: Path) -> list[Finding]:
    """Check a decision record for structural problems.

    Parameters
    ----------
    path : Path
        UTF-8 Markdown record to read.

    Returns
    -------
    list of Finding
        Problems in the record, or an empty list if all checks pass.
    """
    findings: list[Finding] = []
    lines = path.read_text(encoding="utf-8").splitlines()
    if not lines or not re.fullmatch(r"# .+ Decisions", lines[0]):
        findings.append(Finding("title", 1, "first line must be '# AREA Decisions'"))
    section = ""
    content: dict[str, int] = {}
    topics: list[str] = []
    in_fence = False
    for number, line in enumerate(lines, 1):
        if line.startswith("```"):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        for match in _PLACEHOLDER_PATTERN.finditer(line):
            findings.append(
                Finding("placeholder", number, f"unfilled placeholder {match.group()}")
            )
        for match in _LINK_PATTERN.finditer(line):
            target = match.group("target").split("#")[0]
            if (
                target
                and "://" not in target
                and not target.startswith("mailto:")
                and not (path.parent / target).exists()
            ):
                findings.append(Finding("link", number, f"{target} does not exist"))
        if line.startswith("## "):
            section = line[3:].strip()
            content[section] = 0
            if section not in _FIXED_SECTIONS:
                topics.append(section)
            continue
        if not section or not line.strip():
            continue
        content[section] += 1
        if section in topics:
            if line.startswith("- "):
                decision = _DECISION_PATTERN.match(line)
                if decision is None:
                    findings.append(
                        Finding(
                            "decision-format",
                            number,
                            "decision must be '- **TEXT** (status, date): reason'",
                        )
                    )
                else:
                    _check_status(
                        decision["status"], decision["date"], number, findings
                    )
            elif line.startswith("  - "):
                detail = _DETAIL_PATTERN.match(line)
                if detail is None or detail["label"] not in (
                    "Replaces",
                    "Rejected",
                    "Evidence",
                ):
                    findings.append(
                        Finding(
                            "detail-label",
                            number,
                            "detail must start with Replaces, Rejected, or Evidence",
                        )
                    )
                elif detail["label"] == "Replaces":
                    earlier = _EARLIER_PATTERN.search(line)
                    if earlier is None:
                        findings.append(
                            Finding("status", number, "Replaces needs (status, date)")
                        )
                    else:
                        _check_status(
                            earlier["status"], earlier["date"], number, findings
                        )
        elif (
            section == "Open Questions"
            and line.startswith("- ")
            and _QUESTION_PATTERN.match(line) is None
        ):
            findings.append(
                Finding(
                    "open-question",
                    number,
                    "use '- [ ] QUESTION (decided by: DECIDER)'",
                )
            )
    if not topics:
        findings.append(Finding("topic", 1, "record has no topic section"))
    for name, count in content.items():
        if count == 0:
            findings.append(
                Finding("empty-section", 1, f"section {name!r} is empty; remove it")
            )
    if "Sources" not in content:
        findings.append(Finding("sources", 1, "record has no Sources section"))
    return sorted(findings, key=lambda finding: finding.line)


def main() -> int:
    """Print findings as text or JSON.

    Returns
    -------
    int
        1 if the record has findings, otherwise 0.
    """
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("record", type=Path)
    parser.add_argument("--json", action="store_true")
    arguments = parser.parse_args()
    findings = check(arguments.record)
    if arguments.json:
        print(json.dumps([finding._asdict() for finding in findings]))
    else:
        for finding in findings:
            print(
                f"{arguments.record}:{finding.line}: {finding.rule}: {finding.message}"
            )
    return 1 if findings else 0


def _valid_date(text: str) -> bool:
    """Exclude compact ISO dates that omit the two hyphens."""
    try:
        datetime.date.fromisoformat(text)
    except ValueError:
        return False
    return len(text) == 10


def _check_status(
    status: str, date: str | None, line: int, findings: list[Finding]
) -> None:
    if status not in _STATUSES:
        findings.append(
            Finding("status", line, f"status {status!r} is not approved or default")
        )
    if date is not None and not _valid_date(date):
        findings.append(Finding("date", line, f"{date!r} is not a YYYY-MM-DD date"))


if __name__ == "__main__":
    sys.exit(main())
