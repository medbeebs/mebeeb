from abc import ABC

from mebeeb.utils.position import Position


class Lexem(ABC):
    """Abstract base lexem class"""

    def __init__(self, value: str, position: Position | None = None):
        self.value = value
        self.position = position or Position()

    @property
    def _lexem_name(self) -> str:
        return self.__class__.__name__.rstrip("L")

    def __repr__(self):
        return f"<{self._lexem_name}> '{self.value}' at {self.position}"

    def __eq__(self, other: Lexem):
        return type(self) == type(other) and self.value == other.value


class NumberL(Lexem):
    """Represents a number - digits separated by dot"""


class StringL(Lexem):
    """Represents text - characters in between double quotes"""


class IdentifierL(Lexem):
    """Represents an identifier - a token that starts with a letter or an underscore and contains only letters, digits and underscores"""


class PunctuationL(Lexem):
    """Represents a punctuation character - parenthesies, brackets, dots, e.t.c."""


class OperationL(Lexem):
    """Represents an operation (=, +, -, *, /, ...)"""
