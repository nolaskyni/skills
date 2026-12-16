---
name: paper-filing
description:
  Name, verify, and file scientific paper PDFs on disk as `(Author, Year) Title`,
  and check that each has a verified source and the right publication version.
  Use when importing, downloading, renaming, organizing, or auditing a PDF
  library. Not for Zotero records or links, which `zotero-records` handles.
---

# Paper filing

A correctly filed library has one PDF per article, each named
`(Author, Year) Title.pdf`, with a verified source, a known publication version,
and no changes that can't be undone. You can tell by running the checker and
reading the report for each file you filed.

## Companion skill

Use `zotero-records` to create Zotero records or link filed PDFs to them. This
skill finishes first, because a Zotero link points to a final path. If
`zotero-records` isn't available, file the PDFs, list their final paths, and
tell the user that linking is left undone.

## Filename

Use `(Author, Year) Title.pdf`, an APA in-text citation followed by the title.
Derive it from the verified version's metadata, not from the old filename:

- Author: one surname, `A and B` for two, or `A et al.` for three or more. Keep
  compound surnames and technical capitalization.
- Papers that would share a label and year: list surnames until the labels
  differ, as in `(Lara, Elsayed, et al., 2018)`, or all of them, as in
  `(Lara, Cunningham, and Churchland, 2018)`. Give different first authors who
  share a surname their initials, as in `(T. Wang et al., 2026)` and
  `(Y. Wang et al., 2026)`.
- Year: the verified version's year. With no publication year, write `n.d.`
  exactly, as in `(Smith et al., n.d.) Title.pdf`. When auditing, run `undated`
  to list such papers for a recheck. If a recheck finds a year, put the rename
  on the reviewable list of renames, and get the user's approval first when
  Zotero links to the file, as "Decisions for the user" says. A preprint and its
  published version use their own titles and years, and a preprint carries no
  label. Record its version with the source.
- Title: title case, main title only. Drop the subtitle. For a series heading
  with a part number, use the part's own title and keep a number that belongs to
  the main title, as in `Categorial Compositionality II`.
- Edition and volume: `(2nd Edition)`, `(Volume 2)`, or
  `(2nd Edition, Volume 2)`. Omit a first-edition label.
- Characters: ASCII only, without diacritics, such as `Gardenfors`. No colon,
  slash, or leading period.

`scripts/paper_filing.py` builds names and reports violations. It never renames
or moves files. Run it from the skill directory.

```sh
uv run --no-project --python 3.14 scripts/paper_filing.py name --surname Kaufman --surname Shenoy --year 2014 --title "Title: Subtitle"
uv run --no-project --python 3.14 scripts/paper_filing.py name --surname Lara --surname Elsayed --surname Zimnik --year 2018 --title "Title" --listed 2
uv run --no-project --python 3.14 scripts/paper_filing.py check LIBRARY-PATH
uv run --no-project --python 3.14 scripts/paper_filing.py undated LIBRARY-PATH
```

`--listed` sets how many surnames appear before `et al.`. Pass an initial with
the surname, as in `--surname "Y. Wang"`.

`check` reports one `path`, `rule`, and `message` per line, separated by tabs.
Exit status 0 means no findings, 1 means findings, and 2 means an error. It
catches names that break the rules above, files that aren't PDFs, names that
differ only in case, and identical bytes under different names. It can't tell
whether a title is in title case, whether a surname is the right one, whether
two papers need longer labels to tell them apart, or whether a series heading
was trimmed. Those need your judgment. A `series-heading`
finding is a candidate only.

## Source and version

Record three facts separately for each article: its identity, its download
source, and its publication version.

- A published article needs the publisher's or official proceedings' edition. An
  accepted manuscript isn't one, even from a government or university
  repository.
- Use an official preprint server only when no published version is found. Check
  the preprint record for a publication link first. A missing link doesn't prove
  that no publication exists.
- A trustworthy repository can host an accepted manuscript, and a
  publisher-formatted PDF doesn't prove where it came from. Record a download
  URL, a publisher download stamp, or the user's confirmation as the evidence.
- Keep a version label such as "corrected proof" as the PDF states it. Don't
  call it the final edition.
- Treat filenames and cached metadata as clues. Check the PDF's title, authors,
  identifier, and year.

## Handling files

- Put a download in a staging folder first. Check that it is a PDF and the
  intended article before it enters the library. A login page saved as `.pdf`
  and an unrelated article with a similar title both occur.
- A file such as `mmc2.pdf` can be a full article with supplements appended.
  Check what it contains. Skip supplementary files that are separate.
- Never overwrite a file. Keep replaced or removed originals outside the
  library, with their hashes.
- Record each move as you make it, so a retry reuses finished work.
- Report replaced, removed, retained, and unresolved articles separately, and
  reconcile the counts with what you started with.

## Decisions for the user

Ask before you:

- Remove an article that has no acceptable replacement. Don't delete
  automatically.
- Rename or move a file that Zotero links to, because that can break the link.
- Choose a topic folder when the user's folders don't make it clear.
- Proceed when a publisher PDF needs institutional access. Ask the user to
  download it, and record their confirmation as the source.
- Resolve a title or surname that the checker can't, such as a compound surname
  or a series heading.

Prepare a reviewable list of renames and moves before you make any.
