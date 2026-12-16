"""Exercise the paper-filing helper through its command-line interface."""

import importlib.util
import runpy
import subprocess
import sys
from pathlib import Path

import pytest

_SCRIPT = (
    Path(__file__).resolve().parents[3]
    / "skills"
    / "research"
    / "paper-filing"
    / "scripts"
    / "paper_filing.py"
)
_PDF = b"%PDF-1.7\n"


def _run(*arguments: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, "-I", str(_SCRIPT), *arguments],
        capture_output=True,
        text=True,
        check=False,
    )


def _name(
    surnames: list[str], year: str, title: str
) -> subprocess.CompletedProcess[str]:
    flags = [flag for surname in surnames for flag in ("--surname", surname)]
    return _run("name", *flags, "--year", year, "--title", title)


@pytest.mark.parametrize(
    ("surnames", "year", "title", "expected"),
    [
        (
            ["Kaufman", "Churchland", "Ryu", "Shenoy"],
            "2014",
            "Cortical Activity in the Null Space: Permitting Preparation",
            "(Kaufman et al., 2014) Cortical Activity in the Null Space.pdf",
        ),
        (
            ["Phillips", "Wilson"],
            "2011",
            "Categorial Compositionality II",
            "(Phillips and Wilson, 2011) Categorial Compositionality II.pdf",
        ),
        (
            ["Gärdenfors"],
            "2000",
            "Conceptual Spaces",
            "(Gardenfors, 2000) Conceptual Spaces.pdf",
        ),
        (
            ["Buzsáki"],
            "2006",
            "Rhythms of the Brain",
            "(Buzsaki, 2006) Rhythms of the Brain.pdf",
        ),
        (["Møller", "Straße"], "2001", "Test", "(Moller and Strasse, 2001) Test.pdf"),
        (["Anon"], "2020", "COGS: A Benchmark", "(Anon, 2020) COGS.pdf"),
        (
            ["Kandel"],
            "2012",
            "Principles of Neural Science (2nd Edition, Volume 2)",
            "(Kandel, 2012) Principles of Neural Science (2nd Edition, Volume 2).pdf",
        ),
        (
            ["Georgopoulos", "Crutcher", "Schwartz"],
            "1989",
            "Motor Cortical Prediction of Movement Direction",
            "(Georgopoulos et al., 1989) Motor Cortical Prediction of Movement Direction.pdf",
        ),
        (["Smith"], "n.d.", "Old Scan", "(Smith, n.d.) Old Scan.pdf"),
        (
            ["Smith", "Jones", "Lee"],
            "n.d.",
            "Report: Appendix",
            "(Smith et al., n.d.) Report.pdf",
        ),
        (["Smith", "Jones"], "n.d.", "Notes", "(Smith and Jones, n.d.) Notes.pdf"),
        (
            ["Y. Wang", "Li", "Chen"],
            "2026",
            "Rethinking the Evaluation of Harness Evolution",
            "(Y. Wang et al., 2026) Rethinking the Evaluation of Harness Evolution.pdf",
        ),
    ],
)
def test_name_follows_the_approved_scheme(
    surnames: list[str], year: str, title: str, expected: str
) -> None:
    result = _name(surnames, year, title)
    assert (result.returncode, result.stdout.strip()) == (0, expected)


@pytest.mark.parametrize(
    ("surnames", "year", "title"),
    [
        (["Smith"], "", "No Year"),
        (["Smith"], "nd", "No Year"),
        (["Smith"], "N.D.", "No Year"),
        (["Smith"], "n.d", "No Year"),
        (["Smith"], "undated", "No Year"),
        (["Smith"], "20x0", "No Year"),
        (["Smith"], " n.d.", "No Year"),
        (["Smith"], "2020", "Ratio 1:2"),
        (["Smith"], "2020", "A/B Testing"),
        (["Smith"], "2020", ": Subtitle Only"),
        (["李"], "2020", "Title"),
    ],
)
def test_name_refuses_metadata_that_cannot_form_a_valid_name(
    surnames: list[str], year: str, title: str
) -> None:
    result = _name(surnames, year, title)
    assert (result.returncode, result.stdout) == (2, "")


@pytest.mark.parametrize(
    ("surnames", "listed", "expected"),
    [
        (
            ["Lara", "Cunningham", "Churchland"],
            "3",
            "(Lara, Cunningham, and Churchland, 2018) Different Dynamics.pdf",
        ),
        (
            ["Lara", "Elsayed", "Zimnik", "Cunningham", "Churchland"],
            "2",
            "(Lara, Elsayed, et al., 2018) Different Dynamics.pdf",
        ),
        (
            ["Lara", "Elsayed", "Zimnik"],
            "9",
            "(Lara, Elsayed, and Zimnik, 2018) Different Dynamics.pdf",
        ),
        (
            ["Lara", "Churchland"],
            "2",
            "(Lara and Churchland, 2018) Different Dynamics.pdf",
        ),
        (
            ["Lara", "Elsayed", "Zimnik"],
            "1",
            "(Lara et al., 2018) Different Dynamics.pdf",
        ),
    ],
)
def test_name_lists_more_authors_to_tell_papers_apart(
    surnames: list[str], listed: str, expected: str
) -> None:
    flags = [flag for surname in surnames for flag in ("--surname", surname)]
    result = _run(
        "name",
        *flags,
        "--year",
        "2018",
        "--title",
        "Different Dynamics",
        "--listed",
        listed,
    )
    assert (result.returncode, result.stdout.strip()) == (0, expected)


def test_name_refuses_fewer_than_one_listed_author() -> None:
    result = _run(
        "name",
        "--surname",
        "Lara",
        "--surname",
        "Elsayed",
        "--surname",
        "Zimnik",
        "--year",
        "2018",
        "--title",
        "Title",
        "--listed",
        "0",
    )
    assert (result.returncode, result.stdout) == (2, "")


def test_name_requires_a_year_argument() -> None:
    result = _run("name", "--surname", "Smith", "--title", "No Year")
    assert (result.returncode, result.stdout) == (2, "")


def _findings(tmp_path: Path, name: str) -> set[str]:
    (tmp_path / name).write_bytes(_PDF)
    result = _run("check", str(tmp_path))
    return {line.split("\t")[1] for line in result.stdout.splitlines()}


@pytest.mark.parametrize(
    ("name", "rules"),
    [
        ("(Kaufman et al., 2014) Cortical Activity in the Null Space.pdf", set()),
        ("(Churchland and Shenoy, 2012) Neural Population Dynamics.pdf", set()),
        (
            "(Kandel, 2012) Principles of Neural Science (2nd Edition, Volume 2).pdf",
            set(),
        ),
        ("(Phillips and Wilson, 2011) Categorial Compositionality II.pdf", set()),
        ("(Kaufman, 2014) Spatial-Motor Processes.pdf", set()),
        ("(Gärdenfors, 2000) Conceptual Spaces.pdf", {"non-ascii"}),
        ("(Kaufman, 2014) Null Space: Permitting Preparation.pdf", {"colon"}),
        ("(Kaufman, 2014) - Null Space.pdf", {"separator"}),
        ("Kaufman 2014 Null Space.pdf", {"format"}),
        ("Kaufman et al. (2014) Cortical Activity in the Null Space.pdf", {"format"}),
        ("(Kaufman et al. 2014) Null Space.pdf", {"format"}),
        ("(Kaufman et al., 2014)Null Space.pdf", {"format"}),
        (
            "(Y. Wang et al., 2026) Rethinking the Evaluation of Harness Evolution.pdf",
            set(),
        ),
        (
            "(Brando et al., 2021) Training of Capuchin Monkeys (Sapajus apella).pdf",
            set(),
        ),
        ("(Kaufman, n.d.) Null Space.pdf", set()),
        ("(Smith et al., n.d.) Title.pdf", set()),
        ("(Smith and Jones, n.d.) Title.pdf", set()),
        ("(Kaufman, nd) Null Space.pdf", {"format"}),
        ("(Kaufman, N.D.) Null Space.pdf", {"format"}),
        ("(Kaufman, n.d) Null Space.pdf", {"format"}),
        ("(Kaufman, undated) Null Space.pdf", {"format"}),
        ("(Kaufman, n.d.)Null Space.pdf", {"format"}),
        ("(Kaufman, Shenoy, 2014) Null Space.pdf", {"author-label"}),
        ("(Kaufman & Shenoy, 2014) Null Space.pdf", {"author-label"}),
        ("(Lara, Cunningham, and Churchland, 2018) Different Dynamics.pdf", set()),
        ("(Lara, Elsayed, et al., 2018) Conservation of Preparatory Events.pdf", set()),
        ("(Lara, Elsayed, Zimnik, 2018) Conservation.pdf", {"author-label"}),
        ("(Lara, et al., 2018) Conservation.pdf", {"author-label"}),
        (".(Kaufman, 2014) Null Space.pdf", {"leading-period", "format"}),
        ("(Kaufman, 2014) Null  Space.pdf", {"separator"}),
        (
            "(Georgopoulos, 1989) Cognitive Processes. 3. Motor Cortical.pdf",
            {"series-heading"},
        ),
        ("(Kandel, 2012) Principles (1st Edition).pdf", {"edition-label"}),
        ("(Kandel, 2012) Principles (Vol. 2).pdf", {"edition-label"}),
        ("(Kandel, 2012) Principles (2nd Edition Volume 2).pdf", {"edition-label"}),
    ],
)
def test_check_reports_each_violated_rule(
    tmp_path: Path, name: str, rules: set[str]
) -> None:
    assert _findings(tmp_path, name) == rules


def test_check_exit_status_and_report_line(tmp_path: Path) -> None:
    clean = tmp_path / "(Smith, 2020) Title.pdf"
    clean.write_bytes(_PDF)
    assert _run("check", str(tmp_path)).returncode == 0
    (tmp_path / "bad.pdf").write_bytes(_PDF + b"other")
    result = _run("check", str(tmp_path))
    assert result.returncode == 1
    message = (
        "name doesn't match '(Author, Year) Title.pdf', "
        "where Year is four digits or n.d."
    )
    assert result.stdout.splitlines() == [f"{tmp_path / 'bad.pdf'}\tformat\t{message}"]
    assert _run("check", str(tmp_path / "missing")).returncode == 2


def test_check_format_message_mentions_n_d_for_malformed_undated_year(
    tmp_path: Path,
) -> None:
    (tmp_path / "(Kaufman, nd) Null Space.pdf").write_bytes(_PDF)
    result = _run("check", str(tmp_path))
    assert result.returncode == 1
    assert "n.d." in result.stdout.split("\t")[2]


def test_undated_lists_only_names_with_n_d_year(tmp_path: Path) -> None:
    (tmp_path / "(Smith, n.d.) A.pdf").write_bytes(_PDF + b"a")
    (tmp_path / "(Smith et al., n.d.) B.pdf").write_bytes(_PDF + b"b")
    (tmp_path / "(Smith, 2001) C.pdf").write_bytes(_PDF + b"c")
    (tmp_path / "(Smith, nd) D.pdf").write_bytes(_PDF + b"d")
    result = _run("undated", str(tmp_path))
    assert (result.returncode, result.stderr) == (0, "")
    # Paths sort by code point, and a space sorts before a comma.
    assert result.stdout.splitlines() == [
        str(tmp_path / "(Smith et al., n.d.) B.pdf"),
        str(tmp_path / "(Smith, n.d.) A.pdf"),
    ]


def test_undated_prints_nothing_for_empty_directory(tmp_path: Path) -> None:
    result = _run("undated", str(tmp_path))
    assert (result.returncode, result.stdout) == (0, "")


def test_undated_exits_2_for_missing_directory(tmp_path: Path) -> None:
    result = _run("undated", str(tmp_path / "missing"))
    assert (result.returncode, result.stdout) == (2, "")


def test_check_flags_html_saved_as_pdf(tmp_path: Path) -> None:
    (tmp_path / "(Smith, 2020) Title.pdf").write_bytes(b"<html>Sign in</html>")
    result = _run("check", str(tmp_path))
    assert [line.split("\t")[1] for line in result.stdout.splitlines()] == ["not-pdf"]


def test_check_flags_names_differing_only_in_case_within_a_folder(
    tmp_path: Path,
) -> None:
    (tmp_path / "(Smith, 2020) Brain Rhythms.pdf").write_bytes(_PDF + b"a")
    if (tmp_path / "(Smith, 2020) Brain rhythms.pdf").exists():
        pytest.skip("case-insensitive filesystem can't hold both names")
    (tmp_path / "(Smith, 2020) Brain rhythms.pdf").write_bytes(_PDF + b"b")
    sub = tmp_path / "sub"
    sub.mkdir()
    (sub / "(Smith, 2020) Brain Rhythms.pdf").write_bytes(_PDF + b"c")
    result = _run("check", str(tmp_path))
    rules = [line.split("\t")[1] for line in result.stdout.splitlines()]
    assert rules == ["case-collision"]


def test_check_name_flags_names_longer_than_255_bytes() -> None:
    spec = importlib.util.spec_from_file_location("paper_filing", _SCRIPT)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    just_fits = "(Kandel, 2012) " + "A" * (255 - len("(Kandel, 2012) .pdf")) + ".pdf"
    too_long = just_fits.replace("(Kandel, 2012) ", "(Kandel, 2012) A")
    assert len(just_fits.encode()) == 255
    assert module.check_name(Path(just_fits)) == []
    assert [f.rule for f in module.check_name(Path(too_long))] == ["length"]


def test_check_flags_identical_bytes_under_different_names(tmp_path: Path) -> None:
    (tmp_path / "(Smith, 2020) First.pdf").write_bytes(_PDF + b"same")
    (tmp_path / "(Smith, 2020) Second.pdf").write_bytes(_PDF + b"same")
    (tmp_path / "(Smith, 2020) Third.pdf").write_bytes(_PDF + b"different")
    result = _run("check", str(tmp_path))
    lines = result.stdout.splitlines()
    assert len(lines) == 1
    path, rule, message = lines[0].split("\t")
    assert (Path(path).name, rule) == ("(Smith, 2020) Second.pdf", "duplicate-content")
    assert message == f"same bytes as {tmp_path / '(Smith, 2020) First.pdf'}"


def test_check_leaves_the_library_unchanged(tmp_path: Path) -> None:
    (tmp_path / "bad.pdf").write_bytes(_PDF)
    (tmp_path / "(Smith, 2020) Same.pdf").write_bytes(_PDF)
    before = {p.name: p.read_bytes() for p in tmp_path.iterdir()}
    _run("check", str(tmp_path))
    assert {p.name: p.read_bytes() for p in tmp_path.iterdir()} == before


@pytest.mark.parametrize(
    ("function", "inputs"),
    [
        ("author_label", (["Li", "Wu", "Ng"],)),
        ("build_filename", (["Li", "Wu", "Ng"], "2025", "Learning")),
    ],
)
def test_listed_requires_a_keyword(function: str, inputs: tuple[object, ...]) -> None:
    helper = runpy.run_path(str(_SCRIPT))[function]
    with pytest.raises(TypeError, match="positional"):
        helper(*inputs, 2)
