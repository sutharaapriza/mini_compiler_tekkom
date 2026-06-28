from enum import Enum, auto


class NodeType(Enum):
    """Enum untuk semua tipe node AST."""
    PROGRAM = auto()
    VAR_DECL = auto()
    ASSIGNMENT = auto()
    IF_STATEMENT = auto()
    WHILE_STATEMENT = auto()
    PRINT_STATEMENT = auto()
    INPUT_STATEMENT = auto()
    BINARY_OP = auto()
    UNARY_OP = auto()
    NUMBER_LITERAL = auto()
    STRING_LITERAL = auto()
    BOOLEAN_LITERAL = auto()
    IDENTIFIER = auto()
    BLOCK = auto()


class ASTNode:
    """Base class untuk semua node AST."""

    def __init__(self, node_type, line=1, column=1):
        self.node_type = node_type
        self.line = line
        self.column = column

    def __repr__(self):
        return f"{self.__class__.__name__}()"


class Program(ASTNode):
    """Node untuk program utama (root). Berisi daftar statement."""

    def __init__(self, statements=None, line=1, column=1):
        super().__init__(NodeType.PROGRAM, line, column)
        self.statements = statements or []

    def __repr__(self):
        return f"Program({len(self.statements)} statements)"


class VarDecl(ASTNode):
    """Node untuk deklarasi variabel: buat x = expression"""

    def __init__(self, name, value, line=1, column=1):
        super().__init__(NodeType.VAR_DECL, line, column)
        self.name = name
        self.value = value

    def __repr__(self):
        return f"VarDecl('{self.name}')"


class Assignment(ASTNode):
    """Node untuk assignment: identifier = expression"""

    def __init__(self, name, value, line=1, column=1):
        super().__init__(NodeType.ASSIGNMENT, line, column)
        self.name = name
        self.value = value

    def __repr__(self):
        return f"Assignment('{self.name}')"


class IfStatement(ASTNode):
    """Node untuk if-else: kalu condition { ... } [ laen { ... } ]"""

    def __init__(self, condition, then_branch, else_branch=None, line=1, column=1):
        super().__init__(NodeType.IF_STATEMENT, line, column)
        self.condition = condition
        self.then_branch = then_branch
        self.else_branch = else_branch

    def __repr__(self):
        return f"IfStatement(else={'yes' if self.else_branch else 'no'})"


class WhileStatement(ASTNode):
    """Node untuk while loop: selamo condition { ... }"""

    def __init__(self, condition, body, line=1, column=1):
        super().__init__(NodeType.WHILE_STATEMENT, line, column)
        self.condition = condition
        self.body = body

    def __repr__(self):
        return f"WhileStatement()"


class PrintStatement(ASTNode):
    """Node untuk output: tulis expression"""

    def __init__(self, expression, line=1, column=1):
        super().__init__(NodeType.PRINT_STATEMENT, line, column)
        self.expression = expression

    def __repr__(self):
        return f"PrintStatement()"


class InputStatement(ASTNode):
    """Node untuk input: masukke identifier"""

    def __init__(self, name, line=1, column=1):
        super().__init__(NodeType.INPUT_STATEMENT, line, column)
        self.name = name

    def __repr__(self):
        return f"InputStatement('{self.name}')"


class BinaryOp(ASTNode):
    """Node untuk operasi biner: left operator right"""

    def __init__(self, left, operator, right, line=1, column=1):
        super().__init__(NodeType.BINARY_OP, line, column)
        self.left = left
        self.operator = operator
        self.right = right

    def __repr__(self):
        return f"BinaryOp('{self.operator}')"


class UnaryOp(ASTNode):
    """Node untuk operasi unary: operator operand"""

    def __init__(self, operator, operand, line=1, column=1):
        super().__init__(NodeType.UNARY_OP, line, column)
        self.operator = operator
        self.operand = operand

    def __repr__(self):
        return f"UnaryOp('{self.operator}')"


class NumberLiteral(ASTNode):
    """Node untuk literal angka (integer)."""

    def __init__(self, value, line=1, column=1):
        super().__init__(NodeType.NUMBER_LITERAL, line, column)
        self.value = value  # int

    def __repr__(self):
        return f"NumberLiteral({self.value})"


class StringLiteral(ASTNode):
    """Node untuk literal string."""

    def __init__(self, value, line=1, column=1):
        super().__init__(NodeType.STRING_LITERAL, line, column)
        self.value = value  # str tanpa tanda petik

    def __repr__(self):
        return f"StringLiteral('{self.value}')"


class BooleanLiteral(ASTNode):
    """Node untuk literal boolean: bena / salah."""

    def __init__(self, value, line=1, column=1):
        super().__init__(NodeType.BOOLEAN_LITERAL, line, column)
        self.value = value  # bool

    def __repr__(self):
        return f"BooleanLiteral({self.value})"


class Identifier(ASTNode):
    """Node untuk referensi identifier / variabel."""

    def __init__(self, name, line=1, column=1):
        super().__init__(NodeType.IDENTIFIER, line, column)
        self.name = name

    def __repr__(self):
        return f"Identifier('{self.name}')"


class Block(ASTNode):
    """Node untuk blok kode { ... }"""

    def __init__(self, statements=None, line=1, column=1):
        super().__init__(NodeType.BLOCK, line, column)
        self.statements = statements or []

    def __repr__(self):
        return f"Block({len(self.statements)} statements)"
