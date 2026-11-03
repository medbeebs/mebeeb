"""Current exercise: token boundaries must not require whitespace."""

import pytest

from mebeeb.lexer import Lexer, LexerException
from mebeeb.lexer.lexems import (
    IdentifierL,
    NumberL,
    OperationL,
    PunctuationL,
    StringL,
)


@pytest.mark.parametrize(
    ("source", "expected"),
    [
        pytest.param(
            "a=1",
            [IdentifierL("a"), OperationL("="), NumberL("1")],
            id="assignment",
        ),
        pytest.param(
            "left+right",
            [IdentifierL("left"), OperationL("+"), IdentifierL("right")],
            id="identifier-operator-identifier",
        ),
        pytest.param(
            "1+2",
            [NumberL("1"), OperationL("+"), NumberL("2")],
            id="number-operator-number",
        ),
        pytest.param(
            "(value)",
            [PunctuationL("("), IdentifierL("value"), PunctuationL(")")],
            id="identifier-parentheses",
        ),
        pytest.param(
            "(12.5)",
            [PunctuationL("("), NumberL("12.5"), PunctuationL(")")],
            id="decimal-parentheses",
        ),
        pytest.param(
            "first,second",
            [IdentifierL("first"), PunctuationL(","), IdentifierL("second")],
            id="identifier-comma",
        ),
        pytest.param(
            "1,2",
            [NumberL("1"), PunctuationL(","), NumberL("2")],
            id="number-comma",
        ),
        pytest.param(
            'message="hello world"',
            [IdentifierL("message"), OperationL("="), StringL("hello world")],
            id="string-assignment",
        ),
        pytest.param(
            "name# comment\nnext",
            [IdentifierL("name"), IdentifierL("next")],
            id="comment-after-identifier",
        ),
        pytest.param(
            "42# comment",
            [NumberL("42")],
            id="comment-after-number-at-eof",
        ),
        pytest.param(
            "_value12=3.14",
            [IdentifierL("_value12"), OperationL("="), NumberL("3.14")],
            id="identifier-digits-and-decimal",
        ),
    ],
)
def test_tokens_without_whitespace(source, expected):
    assert Lexer().lex(source) == expected


@pytest.mark.parametrize("source", ["name@", "42@"])
def test_unknown_character_after_token_is_not_silently_discarded(source):
    with pytest.raises(LexerException):
        Lexer().lex(source)


@pytest.mark.parametrize("source", ["123abc", "12_name", "3.14value", "a=42next"])
def test_identifier_directly_after_number_raises(source):
    with pytest.raises(LexerException):
        Lexer().lex(source)


@pytest.mark.parametrize("separator", [" ", "\t", "\n"])
def test_whitespace_separates_number_and_identifier(separator):
    assert Lexer().lex("123" + separator + "abc") == [
        NumberL("123"),
        IdentifierL("abc"),
    ]
