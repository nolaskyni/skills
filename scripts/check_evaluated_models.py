# /// script
# requires-python = "==3.14.*"
# ///
"""Report skills missing evaluations on target models.

List space-separated model IDs in `metadata.evaluated-models` only for
recorded comparisons of the current skill with a no-skill run. Compare
those IDs with the targets in `scripts/target-models.txt`.

By default, missing evaluations produce a report and exit status 0.
With `--strict`, they produce exit status 1. Malformed input returns 2.
"""

import argparse
import os
import sys
from collections.abc import Sequence
from pathlib import Path

_REPOSITORY = Path(__file__).resolve().parents[1]
_DEFAULT_TARGETS = Path("scripts") / "target-models.txt"


class InputError(Exception):
    """Raise when the target list or a skill's frontmatter is malformed."""


def read_target_models(path: Path) -> list[str]:
    """Return the model IDs in a target list, ignoring comments and blanks.

    Parameters
    ----------
    path : Path
        File with one model ID per line. Text after `#` is a comment.

    Returns
    -------
    list of str
        Model IDs in file order, without duplicates.

    Raises
    ------
    InputError
        If the file is missing, unreadable, or lists no models.
    """
    try:
        text = path.read_text(encoding="utf-8")
    except OSError as error:
        raise InputError(f"cannot read target models {path}: {error}") from error
    models = []
    for line in text.splitlines():
        model = line.split("#", 1)[0].strip()
        if model and model not in models:
            models.append(model)
    if not models:
        raise InputError(f"no target models listed in {path}")
    return models


def read_evaluated_models(path: Path) -> list[str]:
    """Return the model IDs in a skill's `metadata.evaluated-models`.

    Parameters
    ----------
    path : Path
        A `SKILL.md` file that starts with YAML frontmatter.

    Returns
    -------
    list of str
        Model IDs, or an empty list when the field is absent.

    Raises
    ------
    InputError
        If the frontmatter is missing or unterminated or has a metadata map
        with entries other than simple `key: value` lines.
    """
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except OSError as error:
        raise InputError(f"cannot read {path}: {error}") from error
    if not lines or lines[0].strip() != "---":
        raise InputError(f"{path}: frontmatter must start with '---'")
    try:
        end = next(i for i, line in enumerate(lines[1:], 1) if line.strip() == "---")
    except StopIteration:
        raise InputError(f"{path}: frontmatter has no closing '---'") from None

    in_metadata = False
    for line_number, line in enumerate(lines[1:end], 2):
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if not line[0].isspace():
            in_metadata = line.split(":", 1)[0].strip() == "metadata"
            if in_metadata and line.split(":", 1)[1].strip():
                raise InputError(f"{path}:{line_number}: metadata must be a map")
            continue
        if not in_metadata:
            continue
        key, separator, value = line.strip().partition(":")
        if not separator:
            raise InputError(f"{path}:{line_number}: expected 'key: value' in metadata")
        if key.strip() == "evaluated-models":
            return _unquote(value).split()
    return []


def find_skills(root: Path) -> list[Path]:
    """Return skill files in category and skill order.

    Parameters
    ----------
    root : Path
        Repository root.

    Returns
    -------
    list of Path
        Files matching `skills/*/*/SKILL.md` under the root.
    """
    return sorted((root / "skills").glob("*/*/SKILL.md"))


def main(argv: Sequence[str] | None = None) -> int:
    """Run the check and return the exit status.

    Parameters
    ----------
    argv : Sequence[str] or None
        Arguments to parse, or the command line when omitted.

    Returns
    -------
    int
        0 on success, 1 for missing evaluations in strict mode, or 2 for
        invalid input.
    """
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument(
        "--root", type=Path, default=_REPOSITORY, help="repository root"
    )
    parser.add_argument(
        "--targets",
        type=Path,
        help=f"target model list (default: ROOT/{_DEFAULT_TARGETS})",
    )
    parser.add_argument(
        "--strict", action="store_true", help="exit 1 if any model is missing"
    )
    arguments = parser.parse_args(argv)
    root = arguments.root
    targets_path = arguments.targets or root / _DEFAULT_TARGETS
    annotate = os.environ.get("GITHUB_ACTIONS") == "true"

    try:
        targets = read_target_models(targets_path)
        skills = find_skills(root)
        if not skills:
            raise InputError(f"no skills found under {root / 'skills'}")
        evaluated = {path: read_evaluated_models(path) for path in skills}
    except InputError as error:
        print(f"error: {error}", file=sys.stderr)
        return 2

    is_missing = False
    for path in skills:
        missing = [model for model in targets if model not in evaluated[path]]
        if not missing:
            continue
        is_missing = True
        name = path.parent.name
        message = f"{name}: not evaluated on {' '.join(missing)}"
        if annotate:
            print(f"::warning file={path.relative_to(root)}::{message}")
        else:
            print(message)
    return 1 if is_missing and arguments.strict else 0


def _unquote(value: str) -> str:
    value = value.strip()
    if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
        return value[1:-1]
    return value


if __name__ == "__main__":
    sys.exit(main())
