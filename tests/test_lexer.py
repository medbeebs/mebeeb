import pytest

from mebeeb.lexer import Lexer
from mebeeb.lexer.lexems import IdentifierL, NumberL, OperationL, StringL


def test_variable_definitions():
    source = 'numbr a = 1.0\nstrng b = "123"\nlogic c = true\n'
    expected = [
        IdentifierL("numbr"),
        IdentifierL("a"),
        OperationL("="),
        NumberL("1.0"),
        IdentifierL("strng"),
        IdentifierL("b"),
        OperationL("="),
        StringL("123"),
        IdentifierL("logic"),
        IdentifierL("c"),
        OperationL("="),
        IdentifierL("true"),
    ]
    assert Lexer().lex(source) == expected


def test_advance_moves_past_last_character():
    lexer = Lexer()
    lexer.source_code = "ab"
    lexer.source_code_length = len(lexer.source_code)

    assert lexer.char == "a"
    lexer._advance()
    assert lexer.index == 1
    assert lexer.char == "b"

    lexer._advance()
    assert lexer.index == len(lexer.source_code)
    assert lexer.char is None


@pytest.mark.parametrize("source_code", ["", "a"])
def test_advance_at_eof_preserves_cursor(source_code):
    lexer = Lexer()
    lexer.source_code = source_code
    lexer.source_code_length = len(source_code)
    lexer.index = len(source_code)
    position = (lexer.position.line, lexer.position.column)

    for _ in range(3):
        lexer._advance()
        assert lexer.index == len(source_code)
        assert lexer.char is None
        assert (lexer.position.line, lexer.position.column) == position
