"""Shared source diagnostics for the lexer and future compiler stages."""

from mebeeb.utils.position import Position


class SourceError(Exception):
    """A message with a snapshot of its 1-based source position."""

    def __init__(
        self,
        message: str,
        position: Position,
        *,
        source: str,
        filename: str = "<source>",
        hint: str | None = None,
    ):
        super().__init__(message)
        self.message = message
        self.position = position.copy()
        self.source = source
        self.filename = filename
        self.hint = hint

    def render(self) -> str:
        return format_diagnostic(self)


def _visible(text: str) -> str:
    # Keep one displayed column per tab, matching the lexer. Escape other
    # controls so source text cannot inject terminal control sequences.
    return "".join(
        " " if char == "\t" else char if char.isprintable() else repr(char)[1:-1]
        for char in text
    )


def format_diagnostic(error: SourceError) -> str:
    """Render a source line and caret, including an empty line at EOF."""
    line_number = error.position.line
    column = error.position.column
    lines = error.source.split("\n")
    header = f"Ошибка: {_visible(error.message)}"
    location = f" --> {_visible(error.filename)}:{line_number}:{column}"
    output = [header, location]

    if 1 <= line_number <= len(lines) and column >= 1:
        line = lines[line_number - 1]
        gutter = " " * len(str(line_number))
        padding = " " * len(_visible(line[: column - 1]))
        output.extend(
            [
                f"{gutter} |",
                f"{line_number} | {_visible(line)}",
                f"{gutter} | {padding}^",
            ]
        )

    if error.hint:
        output.append(f"Подсказка: {_visible(error.hint)}")
    return "\n".join(output)
