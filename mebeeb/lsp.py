"""Minimal pygls server: editor buffers -> lexer -> LSP diagnostics.

Run with ``python -m mebeeb.lsp``. stdout belongs exclusively to LSP.
"""

from loguru import logger
from lsprotocol import types
from pygls.lsp.server import LanguageServer
from pygls.workspace import TextDocument

from mebeeb.lexer import Lexer, LexerException


def diagnose(document: TextDocument) -> list[types.Diagnostic]:
    """Analyze the current buffer, without reading the file from disk."""
    try:
        Lexer().lex(document.source, filename=document.uri)
    except LexerException as error:
        # Our positions count Python characters from 1. LSP starts at 0 and
        # uses the client's negotiated encoding (usually UTF-16 in VS Code).
        lines = document.source.split("\n")
        line = error.position.line - 1
        column = error.position.column - 1
        end_column = min(column + 1, len(lines[line]))
        codec = document.position_codec
        start = codec.position_to_client_units(
            lines, types.Position(line=line, character=column)
        )
        end = codec.position_to_client_units(
            lines, types.Position(line=line, character=end_column)
        )
        message = error.message
        if error.hint:
            message += "\n" + error.hint
        return [
            types.Diagnostic(
                range=types.Range(start=start, end=end),
                message=message,
                severity=types.DiagnosticSeverity.Error,
                source="mebeeb",
            )
        ]
    return []  # Publishing [] also removes a previous error in the editor.


def publish_document(server: LanguageServer, uri: str) -> None:
    document = server.workspace.get_text_document(uri)
    server.text_document_publish_diagnostics(
        types.PublishDiagnosticsParams(
            uri=uri, version=document.version, diagnostics=diagnose(document)
        )
    )


def create_server() -> LanguageServer:
    server = LanguageServer("mebeeb", "0.0.0")

    # pygls updates its workspace before invoking these handlers. Both open
    # and incremental change therefore see the complete, latest source.
    @server.feature(types.TEXT_DOCUMENT_DID_OPEN)
    def did_open(ls: LanguageServer, params: types.DidOpenTextDocumentParams):
        publish_document(ls, params.text_document.uri)

    @server.feature(types.TEXT_DOCUMENT_DID_CHANGE)
    def did_change(ls: LanguageServer, params: types.DidChangeTextDocumentParams):
        publish_document(ls, params.text_document.uri)

    @server.feature(types.TEXT_DOCUMENT_DID_CLOSE)
    def did_close(ls: LanguageServer, params: types.DidCloseTextDocumentParams):
        ls.text_document_publish_diagnostics(
            types.PublishDiagnosticsParams(uri=params.text_document.uri, diagnostics=[])
        )

    return server


def main() -> None:
    logger.remove()  # Avoid per-character debug output on every keystroke.
    create_server().start_io()


if __name__ == "__main__":
    main()
