"""ASCII identifiers and numbers; invalid input must not stall tokenization.

This restriction does not specify the alphabet of string contents or comments.
"""

import pytest

from mebeeb.lexer import Lexer, LexerException
from mebeeb.lexer.lexems import IdentifierL, NumberL


@pytest.mark.parametrize(
    ("source", "expected"),
    [
        ("a", IdentifierL("a")),
        ("Z", IdentifierL("Z")),
        ("_", IdentifierL("_")),
        ("_value12", IdentifierL("_value12")),
        ("aZ09_", IdentifierL("aZ09_")),
        ("0", NumberL("0")),
        ("123", NumberL("123")),
        ("12.5", NumberL("12.5")),
    ],
)
def test_ascii_token_advances_cursor(source, expected):
    lexer = Lexer()
    lexer.source_code = source
    lexer.source_code_length = len(source)

    assert lexer._get_lexem() == expected
    assert lexer.index == len(source)
    assert lexer._get_lexem() is None


@pytest.mark.parametrize(
    "invalid",
    [
        pytest.param("я", id="cyrillic-letter"),
        pytest.param("é", id="accented-letter"),
        pytest.param("٢", id="arabic-indic-digit"),
        pytest.param("２", id="fullwidth-digit"),
        pytest.param("²", id="superscript-digit"),
    ],
)
@pytest.mark.parametrize("prefix", ["", "name", "12", "a=1\n"])
def test_non_ascii_letter_or_digit_raises_without_stalling(prefix, invalid):
    lexer = Lexer()
    lexer.source_code = prefix + invalid
    lexer.source_code_length = len(lexer.source_code)

    # Bounded calls avoid hanging the suite if an empty token is returned
    # without advancing. Test behavior, not the implementation's regex helpers.
    with pytest.raises(LexerException):
        for _ in range(len(lexer.source_code) + 1):
            previous_index = lexer.index
            token = lexer._get_lexem()
            if token is None:
                break
            assert token.value, "Lexer returned an empty token"
            assert lexer.index > previous_index, (
                "Lexer returned a token without advancing"
            )
