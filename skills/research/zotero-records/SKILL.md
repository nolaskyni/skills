---
name: zotero-records
description:
  Link filed PDFs to the matching records in a user's Zotero library, and check
  that library for duplicate records, duplicate attachments, and metadata that
  differs from Crossref. Use for requests to attach PDFs to Zotero items, audit
  links, or compare records with Crossref. Not for downloading, naming, or
  filing PDFs (`paper-filing`), exporting citations, or finding papers.
---

# Zotero records

A good result is a library where each requested paper has exactly one record,
each filed PDF has exactly one linked-file attachment under the right record,
and nothing else changed. Show this by reading the library back after the work,
not by reporting what you meant to do.

Work on the library the user names, and on the personal library if they name
none. Use only Zotero's local API at `http://127.0.0.1:23119/api/`. Never read
or write the Zotero database or data folder directly.

## What the user decides

- Which PDFs and records are in scope.
- Which metadata fields change. Change none unless the user approves each
  difference. A record's DOI and item type stay as they are, even when a
  published PDF matches a preprint record. Report the relationship instead.
- Which record a PDF belongs to when more than one record matches. Link neither
  and report the PDF as unresolved.
- Whether to create a missing record. Create none unless the user asked to
  import that paper.

## Checking the library

[`scripts/check_library.py`](scripts/check_library.py) checks exported data and
changes nothing. Export the items you need from the local API, with every page
concatenated into one JSON array, then run it with `uv run`:

- `duplicates items.json` finds records that share a DOI (in any form, such as
  `10.1/ABC` and `https://doi.org/10.1/abc`), repeated attachments to one path,
  and one path linked under several records.
- `links items.json pdfs.json` classifies each PDF in a list of
  `{"path", "doi", "title"}` entries as `linked`, `link`, `ambiguous`, or
  `missing-record`, and lists attachments whose file is missing. Prefer the DOI
  and path from the `paper-filing` manifest.
- `metadata items.json crossref.json` lists each field that differs from the
  Crossref work for the same DOI, with both values. Fetch the Crossref works
  yourself and keep angle-bracketed text, such as `p<0.01`, unchanged.

An exit code of 0 means no findings. Treat findings as a report to the user, not
a to-do list.

## Linking PDFs

1. Link a PDF only at its final path, because a linked-file attachment points to
   a path. If `paper-filing` is available, it produces those paths. If it isn't,
   ask the user whether the PDFs are final before linking.
2. Before the first write, snapshot the existing attachments and rerun
   `duplicates` and `links`, so that existing links are kept and not repeated.
3. Write one attachment at a time and record each result as it completes. After
   a retry or interruption, rerun `links` and finish only what it still lists.
4. Read back each attachment and confirm its parent, path, and that the file
   exists. Then rerun `duplicates` and report the PDFs left unresolved.

## Authorizing writes

Zotero 10 and later refuses a write without a `Zotero-Server-ID` header (HTTP
428) and an API key, which the user grants in a dialog in Zotero's own window.
[`scripts/write_library.py`](scripts/write_library.py) handles this. Give it a
JSON file holding an array of batches, each an array of items, and run it with
`uv run`. It reads the server ID, requests a key, waits for the user's answer,
and posts each batch to `users/0/items`. Put every write for the request in one
file, so one run needs one approval.

- Tell the user before the first write, so they can answer the dialog. "Allow"
  grants a key for one write, and "Always Allow" grants one for the run. A
  denial (403) or rate limit (429) stops the run; report it.
- The script holds the key in memory for one run. Never ask the user for a key,
  and never print, log, or save one. The user does not supply web API keys.
- A new record is an item object. A linked-file attachment has `itemType`
  `attachment`, `parentItem`, `linkMode` `linked_file`, `path` (absolute),
  `contentType`, and `title`. To change an item, post its full current `data`,
  including `key` and `version`, with only the approved field changed.
- Zotero reports each batch's `success` and `failed` entries. A zero exit code
  does not show the library is right, so read the records back as described
  above.
