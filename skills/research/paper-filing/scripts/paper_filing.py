# /// script
# requires-python = "==3.14.*"
# ///
"""Check scientific PDF filenames and build new ones.

The script reads files and never renames, moves, or deletes them.
"""

import argparse
import hashlib
import re
import sys
import unicodedata
from collections.abc import Iterable, Sequence
from pathlib import Path
from typing import NamedTuple

_MAX_NAME_BYTES = 255
_TRANSLITERATIONS = str.maketrans(
    {"ø": "o", "Ø": "O", "ß": "ss", "æ": "ae", "Æ": "AE", "œ": "oe", "Œ": "OE"}
    | {"ł": "l", "Ł": "L", "đ": "d", "Đ": "D", "ı": "i", "þ": "th", "Þ": "Th"}
)
_NAME_PATTERN = re.compile(
    r"^\((?P<authors>.+?), (?P<year>[0-9]{4}|n\.d\.)\) (?P<title>.+)\.pdf$"
)
_YEAR_PATTERN = re.compile(r"[0-9]{4}|n\.d\.")
_AUTHOR_NAME = r"[^,&]+?"
_AUTHOR_PATTERN = re.compile(
    rf"^{_AUTHOR_NAME}"
    rf"(?: and {_AUTHOR_NAME}| et al\."
    rf"|(?:, {_AUTHOR_NAME})+, (?:and {_AUTHOR_NAME}|et al\.))?$"
)
_SERIES_PATTERN = re.compile(r"\.\s*[0-9]+\.\s")
_PAREN_PATTERN = re.compile(r"\(([^()]*)\)")
_EDITION_PATTERN = re.compile(
    r"^(?:[0-9]+(?:st|nd|rd|th) Edition(?:, Volume [0-9]+)?|Volume [0-9]+)$"
)
_EDITION_WORD_PATTERN = re.compile(r"\b(?:Edition|Volume|Vol\.|Ed\.)")
_FIRST_EDITION_PATTERN = re.compile(r"^1st Edition(?:,|$)")


class Finding(NamedTuple):
    """One rule violation found for a path."""

    path: Path
    rule: str
    message: str


def author_label(surnames: Sequence[str], *, listed: int = 1) -> str:
    """Return the author label for surnames in author order.

    Parameters
    ----------
    surnames : Sequence[str]
        Surnames, first author first.
    listed : int, default: 1
        Surnames before `et al.` for three or more authors. Increase this
        count to distinguish papers with the same label and year.

    Returns
    -------
    str
        `A`, `A and B`, or `A et al.`, or with more surnames listed,
        `A, B, et al.` or `A, B, and C`.

    Raises
    ------
    ValueError
        If there are no surnames or `listed` is less than one.
    """
    if not surnames:
        raise ValueError("expected at least one author surname")
    if listed < 1:
        raise ValueError(f"expected at least one listed author, received {listed}")
    if len(surnames) == 1:
        return surnames[0]
    if len(surnames) == 2:
        return f"{surnames[0]} and {surnames[1]}"
    if listed == 1:
        return f"{surnames[0]} et al."
    if listed >= len(surnames):
        return f"{', '.join(surnames[:-1])}, and {surnames[-1]}"
    return f"{', '.join(surnames[:listed])}, et al."


def to_ascii(text: str) -> str:
    """Return text without diacritics.

    Parameters
    ----------
    text : str
        Text that might contain accented letters.

    Returns
    -------
    str
        The ASCII text.

    Raises
    ------
    ValueError
        If a non-ASCII character has no known transliteration.
    """
    decomposed = unicodedata.normalize("NFKD", text.translate(_TRANSLITERATIONS))
    stripped = "".join(c for c in decomposed if not unicodedata.combining(c))
    if not stripped.isascii():
        raise ValueError(f"cannot transliterate {text!r} to ASCII; decide manually")
    return stripped


def main_title(title: str) -> str:
    """Return the title before its subtitle.

    Parameters
    ----------
    title : str
        Full title.

    Returns
    -------
    str
        The main title.

    Raises
    ------
    ValueError
        If the main title is empty.
    """
    head = title.split(": ", 1)[0].strip()
    if not head:
        raise ValueError("title has no text before its subtitle")
    return head


def build_filename(
    surnames: Sequence[str], year: str, title: str, *, listed: int = 1
) -> str:
    """Return `(Author, Year) Title.pdf` for verified metadata.

    Parameters
    ----------
    surnames : Sequence[str]
        Surnames, first author first. Prefix the first surname with an
        initial, as in `Y. Wang`, to tell apart first authors who share a
        surname and a year.
    year : str
        Four-digit publication year of the verified version, or `n.d.` when
        the paper has none.
    title : str
        Title, in title case. The subtitle is dropped.
    listed : int, default: 1
        Surnames to show before `et al.`. See `author_label`.

    Returns
    -------
    str
        The filename.

    Raises
    ------
    ValueError
        If the year, title, or characters can't form a valid name.
    """
    if not _YEAR_PATTERN.fullmatch(year):
        raise ValueError(f"expected a four-digit year or 'n.d.', received {year!r}")
    label = to_ascii(author_label([name.strip() for name in surnames], listed=listed))
    text = to_ascii(main_title(title))
    if any(character in label + text for character in ":/\\"):
        raise ValueError("a colon or slash can't appear in a name; decide manually")
    return f"({label}, {year}) {' '.join(text.split())}.pdf"


def check_name(path: Path) -> list[Finding]:
    """Return findings for the filename of one PDF.

    Parameters
    ----------
    path : Path
        PDF path. Only its name is examined.

    Returns
    -------
    list[Finding]
        One entry per violated rule.
    """
    name = path.name
    findings: list[Finding] = []

    def add(rule: str, message: str) -> None:
        findings.append(Finding(path, rule, message))

    if name.startswith("."):
        add("leading-period", "name starts with a period")
    if not name.isascii():
        add("non-ascii", "name contains non-ASCII characters")
    if ":" in name:
        add("colon", "name contains a colon; drop the subtitle")
    if len(name.encode()) > _MAX_NAME_BYTES:
        add("length", f"name is longer than {_MAX_NAME_BYTES} bytes")
    if " - " in name or "  " in name:
        add("separator", "name contains a hyphen separator or a double space")
    match = _NAME_PATTERN.match(name)
    if match is None:
        add(
            "format",
            "name doesn't match '(Author, Year) Title.pdf', "
            "where Year is four digits or n.d.",
        )
        return findings
    if not _AUTHOR_PATTERN.match(match["authors"]):
        add(
            "author-label",
            "use 'A', 'A and B', 'A et al.', 'A, B, et al.', or 'A, B, and C'",
        )
    title = match["title"]
    if _SERIES_PATTERN.search(title):
        add("series-heading", "title may start with a series heading and part number")
    for group in _PAREN_PATTERN.findall(title):
        if not _EDITION_WORD_PATTERN.search(group):
            continue
        if not _EDITION_PATTERN.match(group):
            add("edition-label", f"label '({group})' isn't '(2nd Edition, Volume 2)'")
        elif _FIRST_EDITION_PATTERN.match(group):
            add("edition-label", "omit the first-edition label")
    return findings


def undated_paths(root: Path) -> list[Path]:
    """Return PDFs under a directory whose names use `n.d.` for the year.

    Parameters
    ----------
    root : Path
        Library directory, searched recursively. Nothing in it changes.

    Returns
    -------
    list[Path]
        Paths whose names match the filename pattern with `n.d.`, in path
        order. The list is for review; it isn't a list of violations.
    """
    return [
        path
        for path in _pdf_paths(root)
        if (match := _NAME_PATTERN.match(path.name)) is not None
        and match["year"] == "n.d."
    ]


def check_library(root: Path) -> list[Finding]:
    """Return findings for every PDF under a directory.

    Parameters
    ----------
    root : Path
        Library directory, searched recursively. Nothing in it changes.

    Returns
    -------
    list[Finding]
        One entry per violated rule, in path order.
    """
    paths = _pdf_paths(root)
    findings: list[Finding] = []
    folded: dict[tuple[Path, str], Path] = {}
    digests: dict[str, Path] = {}
    for path in paths:
        findings.extend(check_name(path))
        with path.open("rb") as stream:
            if stream.read(5) != b"%PDF-":
                findings.append(
                    Finding(path, "not-pdf", "file doesn't start with %PDF-")
                )
        key = (path.parent, unicodedata.normalize("NFC", path.name).casefold())
        if key in folded:
            findings.append(
                Finding(
                    path,
                    "case-collision",
                    f"differs only in case from {folded[key].name}",
                )
            )
        folded.setdefault(key, path)
        digest = _digest(path)
        if digest in digests:
            findings.append(
                Finding(path, "duplicate-content", f"same bytes as {digests[digest]}")
            )
        digests.setdefault(digest, path)
    return findings


def main(arguments: Iterable[str] | None = None) -> int:
    """Run the command line.

    Parameters
    ----------
    arguments : Iterable[str] or None
        Arguments to parse, or `sys.argv` when None.

    Returns
    -------
    int
        0 for no findings or a completed `undated` listing, 1 for findings,
        and 2 for an error.
    """
    options = _parse_arguments(arguments)
    try:
        if options.command == "name":
            print(
                build_filename(
                    options.surname, options.year, options.title, listed=options.listed
                )
            )
            return 0
        if not options.library.is_dir():
            print(f"error: {options.library} is not a directory", file=sys.stderr)
            return 2
        if options.command == "undated":
            for path in undated_paths(options.library):
                print(path)
            return 0
        findings = check_library(options.library)
    except (ValueError, OSError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 2
    for finding in findings:
        print(f"{finding.path}\t{finding.rule}\t{finding.message}")
    return 1 if findings else 0


def _digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _pdf_paths(root: Path) -> list[Path]:
    return sorted(
        p for p in root.rglob("*") if p.is_file() and p.suffix.lower() == ".pdf"
    )


def _parse_arguments(arguments: Iterable[str] | None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    check = commands.add_parser("check", help="report filename and duplicate findings")
    check.add_argument("library", type=Path)
    undated = commands.add_parser(
        "undated", help="list PDFs whose year is n.d., to recheck for a year"
    )
    undated.add_argument("library", type=Path)
    name = commands.add_parser("name", help="print the filename for verified metadata")
    name.add_argument(
        "--surname", action="append", required=True, help="in author order"
    )
    name.add_argument("--year", required=True, help="four digits, or n.d. if undated")
    name.add_argument("--title", required=True)
    name.add_argument(
        "--listed",
        type=int,
        default=1,
        help="surnames to show before et al., to tell apart papers that share a label",
    )
    return parser.parse_args(arguments)


if __name__ == "__main__":
    sys.exit(main())
