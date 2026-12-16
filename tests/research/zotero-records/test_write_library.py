"""Test the Zotero write helper against a local API stub."""

import json
import runpy
import subprocess
import sys
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

import pytest

_SCRIPT = (
    Path(__file__).resolve().parents[3]
    / "skills"
    / "research"
    / "zotero-records"
    / "scripts"
    / "write_library.py"
)
_SERVER_ID = "stubserver1"


class _Stub:
    """A fake Zotero that requires its server ID and a granted key."""

    def __init__(
        self,
        *,
        remember: bool,
        authorize_status: int = 200,
        number_of_revoked_keys: int = 0,
    ) -> None:
        self.remember = remember
        self.number_of_revoked_keys = number_of_revoked_keys
        self.authorize_status = authorize_status
        self.authorizations = 0
        self.number_of_rejected_writes = 0
        self.writes: list[dict[str, object]] = []
        self.valid_keys: set[str] = set()
        stub = self

        class Handler(BaseHTTPRequestHandler):
            def log_message(self, *arguments: object) -> None:
                pass

            def _send(
                self, status: int, body: object, headers: dict[str, str] | None = None
            ):
                payload = json.dumps(body).encode()
                self.send_response(status)
                self.send_header("Content-Type", "application/json")
                self.send_header("Zotero-Server-ID", _SERVER_ID)
                self.send_header("Content-Length", str(len(payload)))
                self.end_headers()
                self.wfile.write(payload)

            def do_GET(self) -> None:
                self._send(200, [])

            def do_POST(self) -> None:
                length = int(self.headers.get("Content-Length", 0))
                body = json.loads(self.rfile.read(length))
                if self.headers.get("Zotero-Server-ID") != _SERVER_ID:
                    self._send(428, {"error": "Zotero-Server-ID not provided"})
                elif self.path.endswith("/local/authorize"):
                    stub.authorizations += 1
                    if stub.authorize_status != 200:
                        self._send(stub.authorize_status, {})
                        return
                    key = f"key{stub.authorizations}"
                    if stub.authorizations > stub.number_of_revoked_keys:
                        stub.valid_keys.add(key)
                    self._send(200, {"key": key, "remember": stub.remember})
                else:
                    key = self.headers.get("Zotero-API-Key")
                    if key not in stub.valid_keys:
                        stub.number_of_rejected_writes += 1
                        self._send(403, {"error": "bad key"})
                        return
                    if not stub.remember:
                        stub.valid_keys.discard(key)
                    stub.writes.append({"key": key, "body": body})
                    self._send(
                        200, {"success": {str(i): f"K{i}" for i in range(len(body))}}
                    )

        self._server = HTTPServer(("127.0.0.1", 0), Handler)
        self.api_root = f"http://127.0.0.1:{self._server.server_port}/api/"
        threading.Thread(target=self._server.serve_forever, daemon=True).start()

    def close(self) -> None:
        self._server.shutdown()
        self._server.server_close()


@pytest.fixture
def make_stub():
    stubs: list[_Stub] = []

    def make(**options: object) -> _Stub:
        stubs.append(_Stub(**options))
        return stubs[-1]

    yield make
    for stub in stubs:
        stub.close()


def _run(tmp_path: Path, stub: _Stub, batches: object):
    path = tmp_path / "batches.json"
    path.write_text(json.dumps(batches), encoding="utf-8")
    result = subprocess.run(
        [sys.executable, str(_SCRIPT), str(path), "--api-root", stub.api_root],
        capture_output=True,
        text=True,
        check=False,
    )
    return result


_ATTACHMENT = {
    "itemType": "attachment",
    "parentItem": "ABCD2345",
    "linkMode": "linked_file",
    "path": "/tmp/paper.pdf",
}


def test_reusable_key_authorizes_once_for_all_batches(tmp_path, make_stub):
    stub = make_stub(remember=True)
    result = _run(tmp_path, stub, [[_ATTACHMENT], [_ATTACHMENT, _ATTACHMENT]])
    assert result.returncode == 0, result.stderr
    assert stub.authorizations == 1
    assert [len(write["body"]) for write in stub.writes] == [1, 2]


def test_single_use_key_is_requested_for_each_batch(tmp_path, make_stub):
    stub = make_stub(remember=False)
    result = _run(tmp_path, stub, [[_ATTACHMENT], [_ATTACHMENT]])
    assert result.returncode == 0, result.stderr
    assert stub.authorizations == 2
    assert len(stub.writes) == 2
    assert stub.number_of_rejected_writes == 0


def test_rejected_key_is_reauthorized_once(tmp_path, make_stub):
    stub = make_stub(remember=True, number_of_revoked_keys=1)
    result = _run(tmp_path, stub, [[_ATTACHMENT]])
    assert result.returncode == 0, result.stderr
    assert stub.authorizations == 2
    assert len(stub.writes) == 1


def test_second_rejection_fails_after_one_retry(tmp_path, make_stub):
    stub = make_stub(remember=True, number_of_revoked_keys=5)
    result = _run(tmp_path, stub, [[_ATTACHMENT]])
    assert result.returncode == 1
    assert "HTTP 403" in result.stderr
    assert stub.authorizations == 2
    assert stub.writes == []


def test_denied_authorization_fails_without_writing(tmp_path, make_stub):
    stub = make_stub(remember=True, authorize_status=403)
    result = _run(tmp_path, stub, [[_ATTACHMENT]])
    assert result.returncode == 1
    assert "error: authorization denied" in result.stderr
    assert stub.writes == []


def test_key_is_never_printed(tmp_path, make_stub):
    stub = make_stub(remember=True)
    result = _run(tmp_path, stub, [[_ATTACHMENT]])
    assert "key1" not in result.stdout + result.stderr


def test_writer_requires_named_options() -> None:
    writer = runpy.run_path(str(_SCRIPT))["Writer"]
    with pytest.raises(TypeError, match="positional"):
        writer("http://localhost/api/", "Test")
