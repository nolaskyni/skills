# /// script
# requires-python = "==3.14.*"
# ///
"""Check Zotero library exports without changing anything.

The script reads JSON that the caller exported from Zotero's local API and
prints findings as JSON. It never contacts Zotero, Crossref, or any other
service, and it never writes to the library.
"""

import argparse
import html
import json
import re
import sys
import unicodedata
import urllib.parse
from collections import defaultdict
from collections.abc import Collection, Iterable, Mapping, Sequence
from pathlib import Path

_DOI_PREFIX = re.compile(r"^(?:https?://(?:dx\.)?doi\.org/|doi:\s*)", re.IGNORECASE)
# Crossref titles carry JATS and HTML markup. Remove only these tags, so
# that text such as "p<0.01" is not mistaken for a tag.
_MARKUP = re.compile(
    r"</?(?:jats:)?(?:i|b|em|strong|sub|sup|sc|scp|italic|bold|roman"
    r"|monospace|underline|title|p)\s*/?>",
    re.IGNORECASE,
)
_YEAR = re.compile(r"(?<!\d)(\d{4})(?!\d)")
_ISO_DATE = re.compile(r"^(\d{4})(?:-(\d{1,2})(?:-(\d{1,2}))?)?$")
_NON_ITEMS = {"attachment", "note", "annotation"}


def normalize_doi(value: str) -> str:
    """Return a DOI in lowercase without a resolver or `doi:` prefix.

    Parameters
    ----------
    value : str
        A bare DOI, a `doi:` string, or a `doi.org` URL.

    Returns
    -------
    str
        The normalized DOI, or an empty string when `value` is blank.
    """
    text = urllib.parse.unquote(value.strip())
    return _DOI_PREFIX.sub("", text).strip().lower()


def normalize_text(value: str) -> str:
    """Return text prepared for comparison, keeping `<` and `>` content.

    Parameters
    ----------
    value : str
        A title or name from Zotero or Crossref.

    Returns
    -------
    str
        The text without JATS or HTML formatting tags, with entities
        decoded, Unicode normalized, case folded, and whitespace collapsed.
    """
    text = unicodedata.normalize("NFKC", html.unescape(_MARKUP.sub("", value)))
    return " ".join(text.casefold().split())


def normalize_path(value: str) -> str:
    """Return a path in Unicode normal form C.

    Parameters
    ----------
    value : str
        File path from an attachment or PDF listing.

    Returns
    -------
    str
        Normalized path for comparison.
    """
    return unicodedata.normalize("NFC", value)


def item_data(item: Mapping[str, object]) -> Mapping[str, object]:
    """Return the fields of a Zotero item.

    Parameters
    ----------
    item : Mapping[str, object]
        API response item or a flat mapping of fields.

    Returns
    -------
    Mapping[str, object]
        Nested `data` mapping if present, otherwise the item itself.
    """
    data = item.get("data")
    return data if isinstance(data, Mapping) else item


def find_duplicates(items: Iterable[Mapping[str, object]]) -> list[dict[str, object]]:
    """Find duplicate records and duplicate linked-file attachments.

    Parameters
    ----------
    items : Iterable[Mapping[str, object]]
        All items of the library scope, with pages already concatenated.

    Returns
    -------
    list[dict[str, object]]
        One finding for each group of records that share a normalized DOI
        (`duplicate-records`), each parent with several attachments to the
        same path (`duplicate-attachments`), and each path linked under
        several parents (`path-shared-by-parents`).
    """
    by_doi: dict[str, list[str]] = defaultdict(list)
    by_parent_path: dict[tuple[str, str], list[str]] = defaultdict(list)
    by_path: dict[str, set[str]] = defaultdict(set)
    for item in items:
        data = item_data(item)
        if data.get("itemType") not in _NON_ITEMS:
            doi = normalize_doi(_field(data, "DOI"))
            if doi:
                by_doi[doi].append(_key(item))
        elif _is_linked_file(data):
            path = normalize_path(_field(data, "path"))
            parent = _field(data, "parentItem")
            by_parent_path[parent, path].append(_key(item))
            by_path[path].add(parent)
    findings: list[dict[str, object]] = []
    for doi, keys in sorted(by_doi.items()):
        if len(keys) > 1:
            findings.append({"kind": "duplicate-records", "doi": doi, "keys": keys})
    for (parent, path), keys in sorted(by_parent_path.items()):
        if len(keys) > 1:
            findings.append(
                {
                    "kind": "duplicate-attachments",
                    "parent": parent,
                    "path": path,
                    "keys": keys,
                }
            )
    for path, parents in sorted(by_path.items()):
        if len(parents) > 1:
            findings.append(
                {
                    "kind": "path-shared-by-parents",
                    "path": path,
                    "parents": sorted(parents),
                }
            )
    return findings


def compare_metadata(
    item: Mapping[str, object], crossref: Mapping[str, object]
) -> list[dict[str, object]]:
    """Compare one Zotero record with its Crossref record.

    Parameters
    ----------
    item : Mapping[str, object]
        A Zotero item, as the API returns it or flattened to its fields.
    crossref : Mapping[str, object]
        The Crossref work, either the whole response or its `message`.

    Returns
    -------
    list[dict[str, object]]
        One difference for each compared field that disagrees, with the
        Zotero and Crossref values. Fields that Crossref lacks are not
        reported.
    """
    data = item_data(item)
    message = _crossref_message(crossref)
    findings: list[dict[str, object]] = []

    def add(field: str, zotero: object, remote: object) -> None:
        findings.append(
            {"key": _key(item), "field": field, "zotero": zotero, "crossref": remote}
        )

    remote_doi = normalize_doi(_first(message.get("DOI")))
    if remote_doi and remote_doi != normalize_doi(_field(data, "DOI")):
        add("DOI", _field(data, "DOI"), _first(message.get("DOI")))
    remote_title = _first(message.get("title"))
    if remote_title and normalize_text(remote_title) != normalize_text(
        _field(data, "title")
    ):
        add("title", _field(data, "title"), remote_title)
    remote_authors = _crossref_authors(message)
    if remote_authors and remote_authors != _zotero_authors(data):
        add("authors", _zotero_authors(data), remote_authors)
    remote_date = _crossref_date(message)
    local_date = _zotero_date(_field(data, "date"))
    shared = min(len(remote_date), len(local_date))
    if remote_date and (not local_date or local_date[:shared] != remote_date[:shared]):
        add("date", _field(data, "date"), "-".join(f"{p:02d}" for p in remote_date))
    pairs = (
        ("publicationTitle", _first(message.get("container-title"))),
        ("volume", _first(message.get("volume"))),
        ("issue", _first(message.get("issue"))),
    )
    for field, remote in pairs:
        if remote and normalize_text(remote) != normalize_text(_field(data, field)):
            add(field, _field(data, field), remote)
    remote_pages = _first(message.get("page"))
    if remote_pages and _page_form(remote_pages) != _page_form(_field(data, "pages")):
        add("pages", _field(data, "pages"), remote_pages)
    return findings


def check_links(
    items: Collection[Mapping[str, object]], pdfs: Iterable[Mapping[str, object]]
) -> dict[str, list[dict[str, object]]]:
    """Report how each filed PDF relates to the library's records.

    Parameters
    ----------
    items : Collection[Mapping[str, object]]
        All items of the library scope.
    pdfs : Iterable[Mapping[str, object]]
        One mapping for each PDF, with `path` and optionally `doi` and
        `title`.

    Returns
    -------
    dict[str, list[dict[str, object]]]
        `pdfs` has one entry for each PDF with `status` set to `linked`
        (a linked-file attachment to this path exists), `link` (exactly one
        record matches, so a link is needed), `ambiguous` (several records
        match), or `missing-record` (none match). A `link` entry has
        `version-mismatch` set when the match came from the title and the
        DOIs differ, as for a preprint record. `broken-links` lists
        linked-file attachments whose file does not exist.
    """
    records = [i for i in items if item_data(i).get("itemType") not in _NON_ITEMS]
    by_doi: dict[str, list[str]] = defaultdict(list)
    by_title: dict[str, list[str]] = defaultdict(list)
    for record in records:
        data = item_data(record)
        doi = normalize_doi(_field(data, "DOI"))
        if doi:
            by_doi[doi].append(_key(record))
        title = normalize_text(_field(data, "title"))
        if title:
            by_title[title].append(_key(record))
    linked: dict[str, set[str]] = defaultdict(set)
    broken: list[dict[str, object]] = []
    for item in items:
        data = item_data(item)
        if _is_linked_file(data):
            path = normalize_path(_field(data, "path"))
            linked[path].add(_field(data, "parentItem"))
            if not Path(path).exists():
                broken.append({"key": _key(item), "path": path})
    results: list[dict[str, object]] = []
    for pdf in pdfs:
        path = normalize_path(str(pdf["path"]))
        entry: dict[str, object] = {"path": path}
        doi = normalize_doi(str(pdf.get("doi") or ""))
        title = normalize_text(str(pdf.get("title") or ""))
        if path in linked:
            entry.update(status="linked", parents=sorted(linked[path]))
        elif doi and doi in by_doi:
            entry.update(_decide(by_doi[doi], "doi"))
        elif title and title in by_title:
            entry.update(_decide(by_title[title], "title"))
            if entry["status"] == "link" and doi:
                entry["version-mismatch"] = True
        else:
            entry["status"] = "missing-record"
        results.append(entry)
    return {"pdfs": results, "broken-links": broken}


def main(argv: Sequence[str] | None = None) -> int:
    """Print the selected library report as JSON.

    Parameters
    ----------
    argv : Sequence[str] or None
        Arguments to parse, or the command line when omitted.

    Returns
    -------
    int
        0 for no findings, 1 for findings, or 2 for invalid input.
    """
    args = _build_parser().parse_args(argv)
    try:
        items = _load(args.items)
        if args.command == "duplicates":
            report: object = find_duplicates(items)
            found = bool(report)
        elif args.command == "metadata":
            remote = {
                normalize_doi(_first(_crossref_message(r).get("DOI"))): r
                for r in _load(args.crossref)
            }
            findings: list[dict[str, object]] = []
            for item in items:
                doi = normalize_doi(_field(item_data(item), "DOI"))
                if doi in remote:
                    findings.extend(compare_metadata(item, remote[doi]))
                elif doi:
                    findings.append({"key": _key(item), "field": "crossref-record"})
            report = findings
            found = bool(report)
        else:
            report = check_links(items, _load(args.pdfs))
            found = bool(report["broken-links"]) or any(
                e["status"] != "linked" for e in report["pdfs"]
            )
    except (OSError, ValueError, TypeError, KeyError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 2
    json.dump(report, sys.stdout, indent=2, ensure_ascii=False)
    sys.stdout.write("\n")
    return int(found)


def _field(data: Mapping[str, object], name: str) -> str:
    value = data.get(name, "")
    return value if isinstance(value, str) else ""


def _key(item: Mapping[str, object]) -> str:
    return str(item.get("key") or item_data(item).get("key", ""))


def _is_linked_file(data: Mapping[str, object]) -> bool:
    return (
        data.get("itemType") == "attachment"
        and data.get("linkMode") == "linked_file"
        and bool(_field(data, "path"))
    )


def _crossref_message(record: Mapping[str, object]) -> Mapping[str, object]:
    message = record.get("message")
    return message if isinstance(message, Mapping) else record


def _first(value: object) -> str:
    if isinstance(value, list):
        return str(value[0]) if value else ""
    return str(value) if value else ""


def _crossref_date(message: Mapping[str, object]) -> list[int]:
    for name in ("issued", "published", "published-print", "published-online"):
        block = message.get(name)
        if isinstance(block, Mapping):
            parts = block.get("date-parts")
            if isinstance(parts, list) and parts and isinstance(parts[0], list):
                return [int(part) for part in parts[0] if part is not None]
    return []


def _zotero_date(text: str) -> list[int]:
    match = _ISO_DATE.match(text.strip())
    if match:
        return [int(part) for part in match.groups() if part]
    year = _YEAR.search(text)
    return [int(year.group(1))] if year else []


def _zotero_authors(data: Mapping[str, object]) -> list[str]:
    names = []
    creators = data.get("creators")
    for creator in creators if isinstance(creators, list) else []:
        if isinstance(creator, Mapping) and creator.get("creatorType") == "author":
            family = _field(creator, "lastName") or _field(creator, "name")
            names.append(normalize_text(family))
    return names


def _crossref_authors(message: Mapping[str, object]) -> list[str]:
    authors = message.get("author")
    names = []
    for author in authors if isinstance(authors, list) else []:
        if isinstance(author, Mapping):
            family = _field(author, "family") or _field(author, "name")
            names.append(normalize_text(family))
    return names


def _page_form(value: str) -> str:
    return re.sub(r"\s*[-‐-―]+\s*", "-", value.strip())


def _decide(keys: Sequence[str], method: str) -> dict[str, object]:
    if len(keys) == 1:
        return {"status": "link", "parent": keys[0], "matched-by": method}
    return {"status": "ambiguous", "candidates": sorted(keys), "matched-by": method}


def _load(path: str) -> list[Mapping[str, object]]:
    content = json.loads(Path(path).read_text(encoding="utf-8"))
    if isinstance(content, dict):
        content = [content]
    if not isinstance(content, list):
        raise TypeError(f"{path} must hold a JSON array of objects")
    return content


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    duplicates = commands.add_parser("duplicates", help="find duplicates")
    duplicates.add_argument("items", help="JSON array of Zotero items")
    metadata = commands.add_parser("metadata", help="compare with Crossref")
    metadata.add_argument("items", help="JSON array of Zotero items")
    metadata.add_argument(
        "crossref", help="JSON array of Crossref works, matched to items by DOI"
    )
    links = commands.add_parser("links", help="match PDFs to records")
    links.add_argument("items", help="JSON array of Zotero items")
    links.add_argument("pdfs", help="JSON array of {path, doi?, title?}")
    return parser


if __name__ == "__main__":
    sys.exit(main())
