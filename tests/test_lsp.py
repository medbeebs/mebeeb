import json
import os
import selectors
import subprocess
import sys
import time
from pathlib import Path

import pytest
from lsprotocol import types
from pygls.workspace import PositionCodec, TextDocument

from mebeeb.lsp import diagnose


@pytest.mark.parametrize(
    ("source", "line", "start", "end"),
    [
        ("a\n@", 1, 0, 1),
        ("5.", 0, 2, 2),
        ('"open', 0, 0, 1),
        ('"😀"@', 0, 4, 5),
    ],
)
def test_diagnostic_ranges_use_zero_based_utf16(source, line, start, end):
    document = TextDocument("untitled:test.mbb", source=source)
    (diagnostic,) = diagnose(document)
    assert diagnostic.range == types.Range(
        start=types.Position(line=line, character=start),
        end=types.Position(line=line, character=end),
    )
    assert diagnostic.severity == types.DiagnosticSeverity.Error
    assert diagnostic.source == "mebeeb"


def test_diagnostic_uses_negotiated_encoding():
    document = TextDocument(
        "untitled:test.mbb",
        source='"😀"@',
        position_codec=PositionCodec(types.PositionEncodingKind.Utf8),
    )
    (diagnostic,) = diagnose(document)
    assert diagnostic.range.start.character == 6
    assert diagnostic.range.end.character == 7


def test_valid_buffer_has_no_diagnostics():
    assert diagnose(TextDocument("untitled:test.mbb", source="a=1.5")) == []


def test_stdio_open_incremental_change_fix_and_close():
    """Exercise real JSON-RPC, workspace synchronization and server shutdown."""
    root = Path(__file__).resolve().parents[1]
    process = subprocess.Popen(
        [sys.executable, "-m", "mebeeb.lsp"],
        cwd=root,
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    selector = selectors.DefaultSelector()
    selector.register(process.stdout, selectors.EVENT_READ)
    buffered = bytearray()

    def send(method, params=None, request_id=None):
        message = {"jsonrpc": "2.0", "method": method}
        if params is not None:
            message["params"] = params
        if request_id is not None:
            message["id"] = request_id
        body = json.dumps(message).encode()
        process.stdin.write(f"Content-Length: {len(body)}\r\n\r\n".encode() + body)
        process.stdin.flush()

    def receive():
        deadline = time.monotonic() + 10
        while True:
            if b"\r\n\r\n" in buffered:
                header, body = buffered.split(b"\r\n\r\n", 1)
                length = int(
                    header.decode().split("Content-Length: ")[1].split("\r\n")[0]
                )
                if len(body) >= length:
                    message = json.loads(body[:length])
                    buffered[:] = body[length:]
                    return message
            remaining = deadline - time.monotonic()
            assert remaining > 0 and selector.select(remaining), (
                "LSP response timed out"
            )
            chunk = os.read(process.stdout.fileno(), 65536)
            assert chunk, "Server closed stdout unexpectedly"
            buffered.extend(chunk)

    def diagnostics():
        response = receive()
        assert response["method"] == "textDocument/publishDiagnostics"
        return response["params"]

    uri = "untitled:integration.mbb"
    try:
        send("initialize", {"processId": None, "capabilities": {}}, request_id=1)
        assert receive()["id"] == 1
        send("initialized", {})
        send(
            "textDocument/didOpen",
            {
                "textDocument": {
                    "uri": uri,
                    "languageId": "mebeeb",
                    "version": 1,
                    "text": "a=1",
                }
            },
        )
        assert diagnostics()["diagnostics"] == []

        send(
            "textDocument/didChange",
            {
                "textDocument": {"uri": uri, "version": 2},
                "contentChanges": [
                    {
                        "range": {
                            "start": {"line": 0, "character": 3},
                            "end": {"line": 0, "character": 3},
                        },
                        "text": "@",
                    }
                ],
            },
        )
        result = diagnostics()
        assert result["version"] == 2
        assert result["diagnostics"][0]["range"]["start"]["character"] == 3

        send(
            "textDocument/didChange",
            {
                "textDocument": {"uri": uri, "version": 3},
                "contentChanges": [{"text": "a=2"}],
            },
        )
        result = diagnostics()
        assert result["version"] == 3
        assert result["diagnostics"] == []
        send("textDocument/didClose", {"textDocument": {"uri": uri}})
        assert diagnostics()["diagnostics"] == []
        send("shutdown", request_id=2)
        assert receive()["id"] == 2
        send("exit")
        assert process.wait(timeout=10) == 0
    finally:
        selector.close()
        if process.poll() is None:
            process.kill()
        process.communicate(timeout=5)
