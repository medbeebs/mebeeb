"""String boundaries: keep escape spellings unchanged in StringL.value.

An odd run of backslashes escapes the next quote; an even run does not.
Escape decoding, unknown escapes and literal newlines are separate decisions.
"""

import pytest

from mebeeb.lexer import Lexer, LexerException
from mebeeb.lexer.lexems import IdentifierL, OperationL, StringL


@pytest.mark.parametrize("content", ["", "hello world", "#=(),", r"a\nb"])
def test_string_preserves_content(content):
    assert Lexer().lex('"' + content + '"') == [StringL(content)]


@pytest.mark.parametrize("slash_count", [0, 2, 4, 6])
def test_quote_after_even_backslashes_closes_string(slash_count):
    content = "text" + "\\" * slash_count
    source = '"' + content + '"+next'
    assert Lexer().lex(source) == [
        StringL(content),
        OperationL("+"),
        IdentifierL("next"),
    ]


@pytest.mark.parametrize("slash_count", [1, 3, 5])
def test_quote_after_odd_backslashes_is_part_of_string(slash_count):
    content = "text" + "\\" * slash_count + '"tail'
    source = '"' + content + '"+next'
    assert Lexer().lex(source) == [
        StringL(content),
        OperationL("+"),
        IdentifierL("next"),
    ]


@pytest.mark.parametrize("slash_count", [1, 3, 5])
def test_escaped_quote_at_eof_does_not_close_string(slash_count):
    source = '"text' + "\\" * slash_count + '"'
    with pytest.raises(LexerException):
        Lexer().lex(source)


@pytest.mark.parametrize("slash_count", [0, 1, 2, 3, 4])
def test_unterminated_string_raises(slash_count):
    source = '"text' + "\\" * slash_count
    with pytest.raises(LexerException):
        Lexer().lex(source)


def test_escape_state_does_not_leak_between_strings():
    first_content = "text" + "\\" * 2
    source = '"' + first_content + '" ""'
    assert Lexer().lex(source) == [StringL(first_content), StringL("")]


@pytest.mark.parametrize(
    "earlier_escape",
    [
        pytest.param('\\"', id="earlier-escaped-quote"),
        pytest.param("\\n", id="earlier-escaped-n"),
    ],
)
def test_separated_escapes_do_not_turn_final_escaped_quote_into_closing_quote(
    earlier_escape,
):
    # Both backslashes have their own following character. The final quote
    # is escaped, so there is no closing delimiter anywhere in this source.
    source = '"' + earlier_escape + "text" + '\\"'
    with pytest.raises(LexerException):
        Lexer().lex(source)


def test_escaped_quote_does_not_swallow_invalid_character_after_real_closing_quote():
    content = r"say \"hi\""
    with pytest.raises(LexerException):
        Lexer().lex('"' + content + '"@')


def test_unterminated_second_string_is_not_hidden_by_first_string():
    source = '"first" "second' + '\\"'
    with pytest.raises(LexerException):
        Lexer().lex(source)


def test_escape_state_resets_after_escaped_ordinary_character():
    content = "\\n" + "text" + "\\" * 2
    assert Lexer().lex('"' + content + '"') == [StringL(content)]


@pytest.mark.parametrize("middle", ["", "xyz", "123"])
def test_two_escaped_quotes_without_closing_quote_raise(middle):
    source = '"' + '\\"' + middle + '\\"'
    with pytest.raises(LexerException):
        Lexer().lex(source)
