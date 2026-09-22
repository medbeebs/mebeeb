from mebeeb.lexer import Lexer
from mebeeb.lexer.lexems import *
from tests.conftest import CodeFixture


def test_variable_definitions(variable_definitions: CodeFixture):
    lexems = Lexer().lex(variable_definitions.source_code)
    assert variable_definitions.lexems == lexems
