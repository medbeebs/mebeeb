import re

from loguru import logger

from mebeeb.utils.position import Position
from mebeeb.utils.timed import Timed

from .lexems import *


class LexerException(Exception):
    pass


def is_valid_identifier(identifier: str):
    return re.fullmatch(r"[A-Za-z0-9_]+", identifier) is not None


def is_valid_number(number: str):
    return re.fullmatch(r"\d+\.?\d*|\.\d+", number) is not None


class Lexer:
    """Mebeeb lexer"""

    def __init__(self):
        self.index = 0
        self.source_code = ""
        self.source_code_length = 0

        self.position = Position()

        logger.debug("Lexer initialized")

    def _peek(self, offset: int = 0):
        """Returns character from source_code by index with offset"""

        if self.source_code_length - 1 > self.index + offset >= 0:
            char = self.source_code[self.index + offset]
            return char

        logger.debug("Reached end of source code while peeking")

    def _pop(self):
        """Returns next character in source code by incrementing index"""

        if self.index < self.source_code_length - 1:
            self.index += 1
            char = self.source_code[self.index]

            if char == "\n":
                self.position.advance_line()
            else:
                self.position.advance_column()

            return char

        logger.debug("Reached end of source code while popping")

    def _lex_number(self, char: str):
        """Tries to lex a number from current position in source code"""

        start_position = self.position.copy()
        token = ""

        while char is not None and not char.isspace():
            if not is_valid_number(token + char):
                raise LexerException(
                    f"Unable to lex token '{token}' as number: unexpected character '{char}' at {self.position}"
                )

            token += char
            char = self._pop()

        logger.debug(f"Lexed number '{token}' at {start_position}")
        return NumberL(token, start_position)

    def _lex_string(self, char: str):
        """Tries to lex a string from current position in source code"""

        start_position = self.position.copy()
        token = ""

        char = self._pop()
        last_char = char

        while char is not None and (char != '"' or last_char == "\\"):
            token += char
            last_char = char
            char = self._pop()

        if char != '"':
            raise LexerException(
                f"Unable to lex token '\"{token}' as string: missing closing double quote at {self.position}"
            )

        logger.debug(f"Lexed string '\"{token}\"' at {start_position}")
        char = self._pop()
        return StringL(token, start_position)

    def _lex_identifier(self, char: str):
        """Tries to lex an identifier from current position in source code"""

        start_position = self.position.copy()
        token = ""

        while char is not None and not char.isspace():
            if not is_valid_identifier(char):
                raise LexerException(
                    f"Unable to lex token '{token}' as identifier: unexpected character '{char}' at {self.position}"
                )

            token += char
            char = self._pop()

        logger.debug(f"Lexed identifier '{token}' at {start_position}")
        return IdentifierL(token, start_position)

    def _lex_punctuation(self, char: str):
        """Tries to lex punctuation character from current position in source code"""

        start_position = self.position.copy()

        logger.debug(f"Lexed punctuation '{char}' at {start_position}")
        self._pop()
        return PunctuationL(char, start_position)

    def _lex_operation(self, char: str):
        """Tries to lex operation character from current position in source code"""

        start_position = self.position.copy()

        logger.debug(f"Lexed operation '{char}' at {start_position}")
        self._pop()
        return OperationL(char, start_position)

    def _get_lexem(self) -> Lexem | None:
        """Returns next lexem in source code"""

        while True:
            char = self._peek()
            while char is not None and char.isspace():
                char = self._pop()

            # Reached end of source code
            if char is None:
                return

            if char.isdigit():
                return self._lex_number(char)

            elif char == '"':
                return self._lex_string(char)

            elif char.isalpha() or char == "_":
                return self._lex_identifier(char)

            elif char in (".", ",", ";", ":", "(", ")", "[", "]", "{", "}"):
                return self._lex_punctuation(char)

            elif char in ("=", "-", "+", "*", "/", "!", "&", "^", "<", ">", "~"):
                return self._lex_operation(char)

            elif char == "#":
                logger.debug(f"Lexed comment at line {self.position.line}")
                while char is not None and char != "\n":
                    char = self._pop()

                continue

            raise LexerException(
                f"Unable to lex token: unexpected character '{char}' at {self.position}"
            )

    def lex(self, source_code: str):
        """Lexes provided source code"""

        self.index = 0
        self.source_code = source_code
        self.source_code_length = len(source_code)

        self.position = Position()

        logger.debug(f"Started lexing {self.source_code_length} characters")

        lexems: list[Lexem] = []

        with Timed() as lexing_timer:
            lexem = self._get_lexem()
            while lexem:
                lexems.append(lexem)
                lexem = self._get_lexem()

        logger.debug(f"Done lexing in {lexing_timer.time}ms")
        return lexems
