import pytest

from mebeeb.lexer import Lexer
from mebeeb.lexer.lexems import IdentifierL, OperationL


@pytest.mark.parametrize(
    "operator",
    [
        "=", "-", "+", "*", "/", "!", "&", "^", "<", ">", "~", "%",
        "**", "//", "==", "!=", "<=", ">=", "+=", "-=", "*=", "/=",
        "%=", "**=", "//=", "&&", "||",
    ],
)
def test_operator_without_surrounding_whitespace(operator):
    assert Lexer().lex("a" + operator + "b") == [
        IdentifierL("a"), OperationL(operator), IdentifierL("b")
    ]


@pytest.mark.parametrize(
    ("source", "expected"),
    [
        ("**=", ["**="]),
        ("//=", ["//="]),
        ("===", ["==", "="]),
        ("***", ["**", "*"]),
        ("* =", ["*", "="]),
        ("> =", [">", "="]),
        ("!=+", ["!=", "+"]),
    ],
)
def test_longest_operator_and_boundaries(source, expected):
    assert Lexer().lex(source) == [OperationL(value) for value in expected]
