from src.ast_nodes import (
    Program, VarDecl, Assignment, IfStatement, WhileStatement,
    PrintStatement, InputStatement, BinaryOp, UnaryOp,
    NumberLiteral, StringLiteral, BooleanLiteral, Identifier, Block,
    NodeType
)


class CodeGenerationError(Exception):
    """Exception untuk error code generation."""

    def __init__(self, message, line=1, column=1):
        self.line = line
        self.column = column
        self.message = f"[CODEGEN ERROR] Line {line}:{column} - {message}"
        super().__init__(self.message)


class CodeGenerator:
    """Code Generator: AST → Python code."""

    def __init__(self):
        self.output_lines = []
        self.indent_level = 0
        self.indent_str = '    '  # 4 spasi

    def indent(self):
        return self.indent_str * self.indent_level

    def emit(self, code):
        """Emit a line of Python code."""
        self.output_lines.append(f"{self.indent()}{code}")

    def emit_raw(self, text):
        """Emit text without indent (for multi-line)."""
        self.output_lines.append(text)

    def generate(self, node):
        """Entry point: generate Python code from AST."""
        self.output_lines = []
        self.indent_level = 0
        self.visit(node)
        return '\n'.join(self.output_lines)

    def visit(self, node):
        """Visitor pattern untuk generate code."""
        if node is None:
            return ''

        node_type = node.node_type

        if node_type == NodeType.PROGRAM:
            return self.visit_program(node)
        elif node_type == NodeType.BLOCK:
            return self.visit_block(node)
        elif node_type == NodeType.VAR_DECL:
            return self.visit_var_decl(node)
        elif node_type == NodeType.ASSIGNMENT:
            return self.visit_assignment(node)
        elif node_type == NodeType.IF_STATEMENT:
            return self.visit_if_statement(node)
        elif node_type == NodeType.WHILE_STATEMENT:
            return self.visit_while_statement(node)
        elif node_type == NodeType.PRINT_STATEMENT:
            return self.visit_print_statement(node)
        elif node_type == NodeType.INPUT_STATEMENT:
            return self.visit_input_statement(node)
        elif node_type == NodeType.BINARY_OP:
            return self.visit_binary_op(node)
        elif node_type == NodeType.UNARY_OP:
            return self.visit_unary_op(node)
        elif node_type == NodeType.NUMBER_LITERAL:
            return str(node.value)
        elif node_type == NodeType.STRING_LITERAL:
            return f"\"{node.value}\""
        elif node_type == NodeType.BOOLEAN_LITERAL:
            return 'True' if node.value else 'False'
        elif node_type == NodeType.IDENTIFIER:
            return node.name
        else:
            raise CodeGenerationError(f"Unknown node type: {node_type}", node.line, node.column)

    def visit_program(self, node):
        """Generate code for program."""
        for i, stmt in enumerate(node.statements):
            if i > 0:
                self.output_lines.append('')
            self.visit(stmt)
        return ''

    def visit_block(self, node):
        """Generate code for block."""
        for i, stmt in enumerate(node.statements):
            self.visit(stmt)

    def visit_var_decl(self, node):
        """Generate: name = value"""
        value_code = self.visit(node.value)
        self.emit(f"{node.name} = {value_code}")

    def visit_assignment(self, node):
        """Generate: name = value"""
        value_code = self.visit(node.value)
        self.emit(f"{node.name} = {value_code}")

    def visit_if_statement(self, node):
        """Generate if-else."""
        cond_code = self.visit(node.condition)
        self.emit(f"if {cond_code}:")

        # Then branch
        if node.then_branch.node_type == NodeType.BLOCK:
            self.indent_level += 1
            self.visit(node.then_branch)
            self.indent_level -= 1
        else:
            self.indent_level += 1
            self.visit(node.then_branch)
            self.indent_level -= 1

        # Else branch
        if node.else_branch:
            self.emit("else:")
            if node.else_branch.node_type == NodeType.BLOCK:
                self.indent_level += 1
                self.visit(node.else_branch)
                self.indent_level -= 1
            else:
                self.indent_level += 1
                self.visit(node.else_branch)
                self.indent_level -= 1

    def visit_while_statement(self, node):
        """Generate while loop."""
        cond_code = self.visit(node.condition)
        self.emit(f"while {cond_code}:")

        if node.body.node_type == NodeType.BLOCK:
            self.indent_level += 1
            self.visit(node.body)
            self.indent_level -= 1
        else:
            self.indent_level += 1
            self.visit(node.body)
            self.indent_level -= 1

    def visit_print_statement(self, node):
        """Generate: print(expression)"""
        expr_code = self.visit(node.expression)
        self.emit(f"print({expr_code})")

    def visit_input_statement(self, node):
        """Generate: name = input()"""
        self.emit(f"{node.name} = input()")

    def visit_binary_op(self, node):
        """Generate binary operation."""
        left_code = self.visit(node.left)
        right_code = self.visit(node.right)
        op = node.operator

        # Map logical operators to Python equivalents
        op_map = {
            '&&': 'and',
            '||': 'or',
        }
        py_op = op_map.get(op, op)

        return f"({left_code} {py_op} {right_code})"

    def visit_unary_op(self, node):
        """Generate unary operation."""
        operand_code = self.visit(node.operand)
        op = node.operator
        return f"{op}{operand_code}"


def main():
    """Testing code generator."""
    import sys
    from src.lexer import Lexer, LexerError as LexicalError
    from src.parser import Parser, ParseError

    if len(sys.argv) > 1:
        with open(sys.argv[1], 'r', encoding='utf-8') as f:
            source = f.read()
    else:
        source = """
buat x = 10
buat y = 20
buat z = x + y
tulis "Hasil:"
tulis z

kalu z > 20 {
    tulis "Besar"
} laen {
    tulis "Kecil"
}

selamo z > 0 {
    tulis z
    z = z - 1
}
"""

    lexer = Lexer(source)
    try:
        tokens = lexer.tokenize()
        parser = Parser(tokens)
        ast = parser.parse()

        generator = CodeGenerator()
        python_code = generator.generate(ast)
        print("# Generated Python Code:\n")
        print(python_code)

    except (LexicalError, ParseError) as e:
        print(f"Error: {e}")


if __name__ == '__main__':
    main()

