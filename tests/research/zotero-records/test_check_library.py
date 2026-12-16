"""Exercise the Zotero library checker through its command line."""

import json
import subprocess
import sys
from pathlib import Path

import pytest

_SCRIPT = (
    Path(__file__).resolve().parents[3]
    / "skills"
    / "research"
    / "zotero-records"
    / "scripts"
    / "check_library.py"
)


def _run(tmp_path: Path, command: str, *payloads: object):
    paths = []
    for index, payload in enumerate(payloads):
        path = tmp_path / f"input{index}.json"
        path.write_text(json.dumps(payload), encoding="utf-8")
        paths.append(str(path))
    result = subprocess.run(
        [sys.executable, str(_SCRIPT), command, *paths],
        capture_output=True,
        text=True,
        check=False,
    )
    output = json.loads(result.stdout) if result.stdout else None
    return result.returncode, output, result.stderr


def _record(key: str, **fields: object) -> dict[str, object]:
    return {"key": key, "data": {"itemType": "journalArticle", **fields}}


def _link(key: str, parent: str, path: str) -> dict[str, object]:
    return {
        "key": key,
        "data": {
            "itemType": "attachment",
            "linkMode": "linked_file",
            "parentItem": parent,
            "path": path,
        },
    }


@pytest.mark.parametrize(
    "second",
    ["https://doi.org/10.1/abc", "http://dx.doi.org/10.1/ABC", "doi:10.1/abc "],
)
def test_duplicate_doi_forms_are_one_record(tmp_path, second):
    items = [_record("A", DOI="10.1/ABC"), _record("B", DOI=second)]
    code, out, _ = _run(tmp_path, "duplicates", items)
    assert code == 1
    assert out == [{"kind": "duplicate-records", "doi": "10.1/abc", "keys": ["A", "B"]}]


def test_different_dois_and_attachments_are_not_duplicate_records(tmp_path):
    items = [
        _record("A", DOI="10.1/abc"),
        _record("B", DOI="10.1/abcd"),
        _link("L1", "A", "/p/a.pdf"),
    ]
    code, out, _ = _run(tmp_path, "duplicates", items)
    assert (code, out) == (0, [])


def test_duplicate_attachments_and_shared_paths(tmp_path):
    items = [
        _record("A", DOI="10.1/a"),
        _record("B", DOI="10.1/b"),
        _link("L1", "A", "/p/a.pdf"),
        _link("L2", "A", "/p/a.pdf"),
        _link("L3", "B", "/p/a.pdf"),
        _link("L4", "B", "/p/other.pdf"),
    ]
    _, out, _ = _run(tmp_path, "duplicates", items)
    kinds = {f["kind"]: f for f in out}
    assert kinds["duplicate-attachments"]["keys"] == ["L1", "L2"]
    assert kinds["path-shared-by-parents"]["parents"] == ["A", "B"]
    assert len(out) == 2


def test_unicode_forms_of_a_path_are_the_same_file(tmp_path):
    composed = "/p/Café.pdf"
    decomposed = "/p/Café.pdf"
    items = [_link("L1", "A", composed), _link("L2", "A", decomposed)]
    _, out, _ = _run(tmp_path, "duplicates", items)
    assert [f["kind"] for f in out] == ["duplicate-attachments"]


def _crossref(**overrides):
    message = {
        "DOI": "10.1/abc",
        "title": ["Memory <i>in</i> flies"],
        "author": [{"given": "Ann", "family": "Lee"}, {"given": "Bo", "family": "Wu"}],
        "issued": {"date-parts": [[2013, 9, 12]]},
        "container-title": ["Nature"],
        "volume": "501",
        "page": "100–110",
    }
    message.update(overrides)
    return {"message": message}


def _matching_record(**overrides):
    fields = {
        "DOI": "https://doi.org/10.1/ABC",
        "title": "Memory in flies",
        "creators": [
            {"creatorType": "author", "firstName": "A.", "lastName": "Lee"},
            {"creatorType": "author", "firstName": "B.", "lastName": "Wu"},
            {"creatorType": "editor", "firstName": "E", "lastName": "Ed"},
        ],
        "date": "2013-09-12",
        "publicationTitle": "Nature",
        "volume": "501",
        "pages": "100-110",
    }
    fields.update(overrides)
    return _record("K1", **fields)


def test_equivalent_metadata_has_no_differences(tmp_path):
    code, out, _ = _run(tmp_path, "metadata", [_matching_record()], [_crossref()])
    assert (code, out) == (0, [])


def test_each_difference_reports_both_values(tmp_path):
    record = _matching_record(
        title="Memory in bees", date="2012", pages="1-9", volume="500"
    )
    code, out, _ = _run(tmp_path, "metadata", [record], [_crossref()])
    assert code == 1
    by_field = {d["field"]: d for d in out}
    assert set(by_field) == {"title", "date", "pages", "volume"}
    assert by_field["title"]["zotero"] == "Memory in bees"
    assert by_field["title"]["crossref"] == "Memory <i>in</i> flies"
    assert by_field["date"]["crossref"] == "2013-09-12"


def test_author_order_difference_is_reported(tmp_path):
    record = _matching_record()
    record["data"]["creators"].reverse()
    _, out, _ = _run(tmp_path, "metadata", [record], [_crossref()])
    assert [d["field"] for d in out] == ["authors"]


def test_angle_bracketed_text_is_kept_when_comparing(tmp_path):
    title = "Effects at p<0.01 and q>2"
    same = _run(
        tmp_path,
        "metadata",
        [_matching_record(title=title)],
        [_crossref(title=[title])],
    )
    assert same[:2] == (0, [])
    # A cleaner that stripped every `<...>` span would reduce both titles
    # to "Effects at p" and miss this difference.
    changed = _run(
        tmp_path,
        "metadata",
        [_matching_record(title="Effects at p<0.05 and q>2")],
        [_crossref(title=[title])],
    )
    assert [d["field"] for d in changed[1]] == ["title"]


def test_metadata_check_never_modifies_its_inputs(tmp_path):
    record = _matching_record(title="Different")
    _run(tmp_path, "metadata", [record], [_crossref()])
    assert json.loads((tmp_path / "input0.json").read_text()) == [record]


def test_links_classify_every_pdf(tmp_path):
    pdf = tmp_path / "Lee (2013) Memory.pdf"
    pdf.write_bytes(b"%PDF")
    items = [
        _record("A", DOI="10.1/a", title="Alpha"),
        _record("B", DOI="10.1/b", title="Beta"),
        _record("C", DOI="10.1/c", title="Twin"),
        _record("D", DOI="10.1/d", title="Twin"),
        _record("P", DOI="10.1/preprint", title="Gamma"),
        _link("L1", "A", str(pdf)),
        _link("L2", "B", str(tmp_path / "gone.pdf")),
    ]
    pdfs = [
        {"path": str(pdf)},
        {"path": "/x/b.pdf", "doi": "https://doi.org/10.1/B"},
        {"path": "/x/twin.pdf", "title": "Twin"},
        {"path": "/x/none.pdf", "doi": "10.1/none", "title": "Nothing"},
        {"path": "/x/g.pdf", "doi": "10.1/published", "title": "Gamma"},
    ]
    code, out, _ = _run(tmp_path, "links", items, pdfs)
    assert code == 1
    status = [(e["path"], e["status"]) for e in out["pdfs"]]
    assert status == [
        (str(pdf), "linked"),
        ("/x/b.pdf", "link"),
        ("/x/twin.pdf", "ambiguous"),
        ("/x/none.pdf", "missing-record"),
        ("/x/g.pdf", "link"),
    ]
    assert out["pdfs"][1]["parent"] == "B"
    assert out["pdfs"][2]["candidates"] == ["C", "D"]
    assert out["pdfs"][4]["parent"] == "P"
    assert out["pdfs"][4]["version-mismatch"] is True
    assert "version-mismatch" not in out["pdfs"][1]
    assert [b["key"] for b in out["broken-links"]] == ["L2"]


def test_rerun_after_linking_reports_nothing_to_do(tmp_path):
    pdf = tmp_path / "a.pdf"
    pdf.write_bytes(b"%PDF")
    items = [_record("A", DOI="10.1/a"), _link("L1", "A", str(pdf))]
    code, out, _ = _run(tmp_path, "links", items, [{"path": str(pdf), "doi": "10.1/a"}])
    assert code == 0
    assert out["pdfs"][0]["status"] == "linked"


def test_unreadable_input_exits_with_usage_error(tmp_path):
    result = subprocess.run(
        [sys.executable, str(_SCRIPT), "duplicates", str(tmp_path / "none.json")],
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 2
    assert "error" in result.stderr
