from abc import ABC

from mebeeb.utils.position import Position


class ASTNode(ABC):
    """Abstract base AST tree node"""

    def __init__(self, position: Position | None = None):
        self.position = position or Position()

    @property
    def _node_name(self):
        return self.__class__.__name__.rstrip("N")

    def __repr__(self):
        return f"<{self._node_name}> at {self.position}"


class StatementN(ASTNode):
    """Abstract statement node"""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)


class ExpressionStatementN(ASTNode):
    pass


class ModuleN(ASTNode):
    def __init__(self, name: str, statements: list[StatementN], *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.name = name
        self.children = statements

    def __repr__(self):
        return f"<{self._node_name}"


class ProgramN(ASTNode):
    def __init__(self, modules: dict[str, ModuleN], *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.modules = modules
