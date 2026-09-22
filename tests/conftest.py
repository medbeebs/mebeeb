import pytest

from mebeeb.lexer.lexems import *
from mebeeb.parser.ast import ASTNode


class CodeFixture:
    def __init__(
        self,
        source_code: str | None = None,
        lexems: list[Lexem] | None = None,
        ast: ASTNode | None = None,
    ):
        self.source_code = source_code
        self.lexems = lexems
        self.ast = ast


@pytest.fixture
def variable_definitions():
    source_code = """numbr a = 1.0
strng b = "123"
logic c = true
"""

    lexems = [
        # Number definition on first line
        IdentifierL("numbr"),
        IdentifierL("a"),
        OperationL("="),
        NumberL("1.0"),
        # String definition on second line
        IdentifierL("strng"),
        IdentifierL("b"),
        OperationL("="),
        StringL("123"),
        # Logic definition on second line
        IdentifierL("logic"),
        IdentifierL("c"),
        OperationL("="),
        IdentifierL("true"),
    ]

    return CodeFixture(source_code, lexems)
