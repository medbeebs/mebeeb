import re

from loguru import logger

from mebeeb.diagnostics import SourceError
from mebeeb.utils.position import Position
from mebeeb.utils.timed import Timed

from .lexems import *


class LexerException(SourceError):
    pass


def is_valid_identifier_start(char: str):
    return re.fullmatch(r"[A-Za-z_]", char) is not None


def is_valid_identifier(identifier: str):
    return re.fullmatch(r"[A-Za-z0-9_]+", identifier) is not None


def is_valid_number_start(char: str):
    return re.fullmatch(r"[0-9]", char) is not None


def is_valid_number(number: str):
    return re.fullmatch(r"[0-9]+(\.[0-9]+)?", number) is not None


def is_valid_puntuation(char: str):
    return char in (".", ",", ";", ":", "(", ")", "[", "]", "{", "}")


def is_valid_operator_start(char: str):
    return char in ("=", "-", "+", "*", "/", "!", "|", "&", "^", "<", ">", "~", "%")


def is_valid_operator(operator: str):
    return is_valid_operator_start(operator) or operator in (
        "**",
        "//",
        "==",
        "!=",
        "<=",
        ">=",
        "+=",
        "-=",
        "*=",
        "/=",
        "%=",
        "**=",
        "//=",
        "&&",
        "||",
    )


class Lexer:
    """Mebeeb lexer"""

    def __init__(self):
        self.index = 0
        self.source_code = ""
        self.source_code_length = 0
        self.filename = "<source>"

        self.position = Position()

        logger.debug("Lexer initialized")

    def _error(self, message: str, *, position: Position | None = None, hint: str | None = None):
        return LexerException(
            message,
            position if position is not None else self.position,
            source=self.source_code,
            filename=self.filename,
            hint=hint,
        )

    @property
    def char(self) -> str | None:
        return (
            self.source_code[self.index]
            if self.index < self.source_code_length
            else None
        )

    def _advance(self) -> None:
        """Advance one character, updating position from the character left behind.

        At EOF, leave the cursor and position unchanged. Returns nothing;
        read the current character through the char property after advancing.
        """

        if self.index < self.source_code_length:
            if self.char == "\n":
                self.position.advance_line()
            else:
                self.position.advance_column()

            self.index += 1

        logger.debug("Reached end of source code while popping")

    def _lex_number(self):
        """Tries to lex a number from current position in source code"""

        start_position = self.position.copy()
        token = ""

        # Read the integer part first. A dot is allowed during construction,
        # even though a number ending in a dot is not a complete literal.
        while self.char is not None and is_valid_number_start(self.char):
            token += self.char
            self._advance()

        if self.char == ".":
            token += self.char
            self._advance()

            if self.char is None or not is_valid_number_start(self.char):
                raise self._error(
                    "После десятичной точки ожидается цифра",
                )

            while self.char is not None and is_valid_number_start(self.char):
                token += self.char
                self._advance()

        if self.char is not None and (
            self.char == "." or is_valid_identifier_start(self.char)
        ):
            raise self._error(
                f"Недопустимый символ {self.char!r} после числа",
            )

        logger.debug(f"Lexed number '{token}' at {start_position}")
        return NumberL(token, start_position)

    def _lex_string(self):
        """Tries to lex a string from current position in source code"""

        start_position = self.position.copy()
        token = ""

        self._advance()

        escaping = False
        while self.char is not None and (self.char != '"' or escaping):
            token += self.char
            if escaping:
                if self.char not in 'ntbra\\"':
                    raise self._error(
                        f"Неизвестная escape-последовательность: {chr(92) + self.char!r}",
                        hint='Допустимы n, t, b, r, a, обратный слеш и двойная кавычка',
                    )
                escaping = False
            elif self.char == "\\":
                escaping = True

            self._advance()

        if self.char != '"':
            raise self._error(
                "Строка не закрыта",
                position=start_position,
                hint="Добавь закрывающую двойную кавычку",
            )

        logger.debug(f"Lexed string '\"{token}\"' at {start_position}")
        self._advance()
        return StringL(token, start_position)

    def _lex_identifier(self):
        """Tries to lex an identifier from current position in source code"""

        start_position = self.position.copy()
        token = ""

        while (
            self.char is not None
            and not self.char.isspace()
            and is_valid_identifier(self.char)
        ):
            token += self.char
            self._advance()

        logger.debug(f"Lexed identifier '{token}' at {start_position}")
        return IdentifierL(token, start_position)

    def _lex_punctuation(self):
        """Tries to lex punctuation character from current position in source code"""

        start_position = self.position.copy()

        logger.debug(f"Lexed punctuation '{self.char}' at {start_position}")
        char = self.char
        self._advance()
        return PunctuationL(char, start_position)

    def _lex_operation(self):
        """Tries to lex operation character from current position in source code"""

        start_position = self.position.copy()
        token = ""

        while (
            self.char is not None
            and not self.char.isspace()
            and is_valid_operator(token + self.char)
        ):
            token += self.char
            self._advance()

        logger.debug(f"Lexed operation '{token}' at {start_position}")
        return OperationL(token, start_position)

    def _get_lexem(self) -> Lexem | None:
        """Returns next lexem in source code"""

        while True:
            while self.char is not None and self.char.isspace():
                self._advance()

            # Reached end of source code
            if self.char is None:
                return

            if is_valid_number_start(self.char):
                return self._lex_number()

            elif self.char == '"':
                return self._lex_string()

            elif is_valid_identifier_start(self.char):
                return self._lex_identifier()

            elif is_valid_puntuation(self.char):
                return self._lex_punctuation()

            elif is_valid_operator_start(self.char):
                return self._lex_operation()

            elif self.char == "#":
                logger.debug(f"Lexed comment at line {self.position.line}")
                while self.char is not None and self.char != "\n":
                    self._advance()

                continue

            raise self._error(
                f"Неожиданный символ {self.char!r}",
            )

    def lex(self, source_code: str, *, filename: str = "<source>"):
        """Lexes provided source code"""

        self.index = 0
        self.source_code = source_code
        self.filename = filename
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
