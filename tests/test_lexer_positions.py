"""Positions are 1-based; a token stores its starting position.

An LF moves the cursor to column 1 of the next line. Every other
character, including a tab, advances one column (no visual tab stops).
EOF is the position immediately after the last character.
"""

import pytest

from mebeeb.lexer import Lexer


@pytest.mark.parametrize(
    ("source", "expected"),
    [
        pytest.param("a=12", [(1, 1), (1, 2), (1, 3)], id="adjacent-tokens"),
        pytest.param("a\nb", [(1, 1), (2, 1)], id="newline"),
        pytest.param("\n\na", [(3, 1)], id="leading-empty-lines"),
        pytest.param("a\n  b", [(1, 1), (2, 3)], id="indentation"),
        pytest.param("\tvalue", [(1, 2)], id="tab-is-one-column"),
        pytest.param("a# comment\nb", [(1, 1), (2, 1)], id="comment"),
        pytest.param('"hi"+x', [(1, 1), (1, 5), (1, 6)], id="string"),
    ],
)
def test_token_start_positions(source, expected):
    tokens = Lexer().lex(source)
    assert [
        (token.position.line, token.position.column) for token in tokens
    ] == expected


@pytest.mark.parametrize(
    ("source", "expected"),
    [
        pytest.param("", (1, 1), id="empty"),
        pytest.param("a", (1, 2), id="single-character"),
        pytest.param("abc", (1, 4), id="identifier"),
        pytest.param("a\n", (2, 1), id="trailing-newline"),
        pytest.param("a\nb", (2, 2), id="second-line"),
    ],
)
def test_eof_position_is_after_last_character(source, expected):
    lexer = Lexer()
    lexer.lex(source)
    assert lexer.index == len(source)
    assert (lexer.position.line, lexer.position.column) == expected

    lexer._advance()
    assert (lexer.position.line, lexer.position.column) == expected
