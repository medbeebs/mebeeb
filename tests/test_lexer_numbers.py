import pytest

from mebeeb.lexer import Lexer, LexerException, is_valid_number
from mebeeb.lexer.lexems import NumberL, OperationL, PunctuationL


@pytest.mark.parametrize("source", ["0", "123", "0.0", "12.5", "001.025"])
def test_complete_number(source):
    assert is_valid_number(source)
    assert Lexer().lex(source) == [NumberL(source)]


@pytest.mark.parametrize("source", ["5.", "5. ", "5.+2", "1..2", "1.2.3"])
def test_incomplete_or_repeated_decimal_point_raises(source):
    with pytest.raises(LexerException):
        Lexer().lex(source)


@pytest.mark.parametrize("source", ["", ".5", "5.", "1.2.3", "12abc"])
def test_number_validator_rejects_incomplete_literals(source):
    assert not is_valid_number(source)


def test_decimal_leaves_following_delimiters_for_next_tokens():
    assert Lexer().lex("(12.5+0.25)") == [
        PunctuationL("("),
        NumberL("12.5"),
        OperationL("+"),
        NumberL("0.25"),
        PunctuationL(")"),
    ]
