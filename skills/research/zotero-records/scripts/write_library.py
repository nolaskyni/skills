# /// script
# requires-python = "==3.14.*"
# ///
"""Write items to Zotero's local API, handling its authorization dialog.

Read a JSON array of batches, each containing item objects. Post the
batches in order and print each JSON response.

Zotero 10 and later require a `Zotero-Server-ID` header and an API key
granted through Zotero's dialog. Keep the key in memory for one run.
To use one "Always Allow" approval, put all batches in one file.
"""

import argparse
import json
import sys
import urllib.error
import urllib.request
from collections.abc import Sequence

DEFAULT_API_ROOT = "http://127.0.0.1:23119/api/"
# The user answers a dialog in Zotero, so authorization waits for minutes.
AUTHORIZATION_TIMEOUT_SECONDS = 300
WRITE_TIMEOUT_SECONDS = 60
# Statuses that mean the key was consumed, revoked, or from another server.
_REAUTHORIZE_STATUSES = {401, 403, 412, 428}


class ZoteroWriteError(RuntimeError):
    """A write or authorization that Zotero refused."""


def read_server_id(api_root: str) -> str:
    """Return the `Zotero-Server-ID` header of the local API.

    Parameters
    ----------
    api_root : str
        The local API root, ending in a slash.

    Returns
    -------
    str
        The server ID.

    Raises
    ------
    ZoteroWriteError
        If Zotero is unreachable or sends no server ID.
    """
    try:
        with urllib.request.urlopen(
            f"{api_root}users/0/items?limit=1", timeout=10
        ) as response:
            server_id: str | None = response.headers.get("Zotero-Server-ID")
    except OSError as error:
        raise ZoteroWriteError(f"cannot reach Zotero's local API: {error}") from error
    if not server_id:
        raise ZoteroWriteError(
            "Zotero sent no Zotero-Server-ID; local writes need Zotero 10"
        )
    return server_id


def authorize(api_root: str, server_id: str, app_name: str) -> tuple[str, bool]:
    """Ask Zotero to grant a write key and wait for the user's answer.

    Parameters
    ----------
    api_root : str
        The local API root, ending in a slash.
    server_id : str
        The value of `read_server_id`.
    app_name : str
        The name that Zotero's dialog shows.

    Returns
    -------
    tuple[str, bool]
        The granted key, and whether it is reusable ("Always Allow").

    Raises
    ------
    ZoteroWriteError
        If Zotero refuses or rate-limits the request or returns no key.
    """
    request = urllib.request.Request(
        f"{api_root}local/authorize",
        data=json.dumps({"appName": app_name}).encode(),
        method="POST",
        headers={"Content-Type": "application/json", "Zotero-Server-ID": server_id},
    )
    try:
        with urllib.request.urlopen(
            request, timeout=AUTHORIZATION_TIMEOUT_SECONDS
        ) as response:
            granted = json.load(response)
    except urllib.error.HTTPError as error:
        reasons = {
            403: "denied in Zotero's dialog",
            429: "rate-limited; wait and retry",
        }
        reason = reasons.get(error.code, f"HTTP {error.code}")
        raise ZoteroWriteError(f"authorization {reason}") from error
    key = granted.get("key") if isinstance(granted, dict) else None
    if not key:
        raise ZoteroWriteError("Zotero granted no key")
    return key, bool(granted.get("remember"))


class Writer:
    """Post batches of items, authorizing when Zotero asks for a key.

    Discard single-use keys after each write. Keep reusable keys for the
    lifetime of this writer unless Zotero rejects them.

    Parameters
    ----------
    api_root : str, optional
        Local Zotero API URL ending in a slash.
    app_name : str, optional
        Name shown in Zotero's authorization dialog.
    """

    def __init__(
        self, *, api_root: str = DEFAULT_API_ROOT, app_name: str = "Claude Code"
    ) -> None:
        self.api_root = api_root
        self.app_name = app_name
        self._key: str | None = None
        self._is_reusable = False

    def post_items(self, items: Sequence[object]) -> object:
        """Post one batch to `users/0/items` and return Zotero's response.

        Request a new key once if Zotero rejects the first one.

        Parameters
        ----------
        items : Sequence[object]
            JSON-serializable Zotero items to write.

        Returns
        -------
        object
            Decoded JSON response from Zotero.

        Raises
        ------
        ZoteroWriteError
            If authorization or the write fails.
        """
        for attempt in range(2):
            server_id = read_server_id(self.api_root)
            if self._key is None:
                self._key, self._is_reusable = authorize(
                    self.api_root, server_id, self.app_name
                )
            request = urllib.request.Request(
                f"{self.api_root}users/0/items",
                data=json.dumps(list(items)).encode(),
                method="POST",
                headers={
                    "Content-Type": "application/json",
                    "Zotero-Server-ID": server_id,
                    "Zotero-API-Key": self._key,
                },
            )
            try:
                with urllib.request.urlopen(
                    request, timeout=WRITE_TIMEOUT_SECONDS
                ) as response:
                    result = json.load(response)
            except urllib.error.HTTPError as error:
                self._key = None
                if error.code in _REAUTHORIZE_STATUSES and attempt == 0:
                    continue
                detail = error.read().decode(errors="replace")[:300]
                raise ZoteroWriteError(f"HTTP {error.code}: {detail}") from error
            if not self._is_reusable:
                self._key = None
            return result
        raise ZoteroWriteError("unreachable")


def main(argv: Sequence[str] | None = None) -> int:
    """Post each batch in a file and print the responses as JSON lines.

    Parameters
    ----------
    argv : Sequence[str] or None
        Arguments to parse, or the command line when omitted.

    Returns
    -------
    int
        0 if all writes succeed, or 1 if any write fails.
    """
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("batches", help="JSON file holding an array of item arrays")
    parser.add_argument("--api-root", default=DEFAULT_API_ROOT)
    parser.add_argument("--app-name", default="Claude Code")
    arguments = parser.parse_args(argv)
    with open(arguments.batches, encoding="utf-8") as handle:
        batches = json.load(handle)
    writer = Writer(api_root=arguments.api_root, app_name=arguments.app_name)
    status = 0
    for batch in batches:
        try:
            result = writer.post_items(batch)
        except ZoteroWriteError as error:
            print(f"error: {error}", file=sys.stderr)
            return 1
        print(json.dumps(result))
        if isinstance(result, dict) and result.get("failed"):
            status = 1
    return status


if __name__ == "__main__":
    sys.exit(main())
