import pytest
from click.testing import CliRunner

from mebeeb.__main__ import main
from mebeeb.diagnostics import SourceError, format_diagnostic
from mebeeb.lexer import Lexer, LexerException
from mebeeb.utils.position import Position


def test_diagnostic_renders_source_and_caret():
    error = SourceError(
        "Неожиданный символ '@'",
        Position(2, 3),
        source="first\n  @",
        filename="example.mb",
    )
    assert format_diagnostic(error) == (
        "Ошибка: Неожиданный символ '@'\n --> example.mb:2:3\n  |\n2 |   @\n  |   ^"
    )


def test_error_copies_position():
    position = Position(1, 2)
    error = SourceError("problem", position, source="ab")
    position.advance_line()
    assert (error.position.line, error.position.column) == (1, 2)
    assert str(error) == "problem"


@pytest.mark.parametrize(
    ("source", "position", "snippet"),
    [
        ("", Position(1, 1), "1 | \n  | ^"),
        ("a\n", Position(2, 1), "2 | \n  | ^"),
        ("5.", Position(1, 3), "1 | 5.\n  |   ^"),
        ("\t@", Position(1, 2), "1 |  @\n  |  ^"),
        ("\x1b@", Position(1, 2), "1 | \\x1b@\n  |     ^"),
        ("\n" * 9 + "@", Position(10, 1), "10 | @\n   | ^"),
    ],
)
def test_diagnostic_boundaries_and_alignment(source, position, snippet):
    assert snippet in SourceError("problem", position, source=source).render()


@pytest.mark.parametrize(
    ("source", "position", "message"),
    [
        ("a\n@", (2, 1), "Неожиданный символ"),
        ("12abc", (1, 3), "после числа"),
        ("5.", (1, 3), "ожидается цифра"),
        ('a="hello', (1, 3), "Строка не закрыта"),
        ('"\\q"', (1, 3), "escape-последовательность"),
    ],
)
def test_lexer_errors_carry_source_context(source, position, message):
    lexer = Lexer()
    with pytest.raises(LexerException) as caught:
        lexer.lex(source, filename="example.mb")
    error = caught.value
    assert isinstance(error, SourceError)
    assert error.source == source
    assert error.filename == "example.mb"
    assert (error.position.line, error.position.column) == position
    assert message in error.message
    lexer.lex("next")
    assert error.source == source
    assert (error.position.line, error.position.column) == position


def test_cli_prints_diagnostic_to_stderr_without_traceback(tmp_path):
    path = tmp_path / "bad.mb"
    path.write_text("a\n@", encoding="utf-8")
    result = CliRunner().invoke(main, [str(path)])
    assert result.exit_code == 1
    assert result.stdout == ""
    assert f"{path}:2:1" in result.stderr
    assert "2 | @\n  | ^" in result.stderr
    assert "Traceback" not in result.stderr


def test_cli_accepts_valid_source(tmp_path):
    path = tmp_path / "good.mb"
    path.write_text("a=1.5", encoding="utf-8")
    result = CliRunner().invoke(main, [str(path)])
    assert result.exit_code == 0
    assert "3 токенов" in result.stdout
    assert result.stderr == ""
