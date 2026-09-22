class Position:
    """Helper class for token, lexem, node position"""

    def __init__(self, line: int = 1, column: int = 1):
        self.line = line
        self.column = column

    def advance_column(self):
        """Increments column number"""

        self.column += 1

        return self

    def advance_line(self):
        """Increments line number, resetting column"""

        self.line += 1
        self.column = 0

        return self

    def copy(self):
        """Returns deep copy of position"""

        return Position(self.line, self.column)

    def __str__(self):
        return f"({self.line}:{self.column})"
