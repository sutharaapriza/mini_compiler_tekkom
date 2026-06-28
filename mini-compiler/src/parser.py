# Mini Compiler Bahasa Palembang - Parser (Syntax Analyzer)
# Mata Kuliah: Teknik Kompilasi
#
# Fungsi: Mengubah token stream menjadi AST (Abstract Syntax Tree)
# Menggunakan metode recursive descent parsing.

from src.lexer import TokenType, Token, LexerError as LexicalError
from src.ast_nodes import (
    Program, VarDecl, Assignment, IfStatement, WhileStatement,
    PrintStatement, InputStatement, BinaryOp, UnaryOp,
    NumberLiteral, StringLiteral, BooleanLiteral, Identifier, Block
)


class ParseError(Exception):
    """Exception untuk error sintaks."""

    def __init__(self, message, line=1, column=1):
        self.line = line
        self.column = column
        self.message = f"[EROR SINTAKS] Baris {line}:{column} - {message}"
        super().__init__(self.message)


class Parser:
    """Recursive Descent Parser untuk Bahasa Palembang."""

    def __init__(self, tokens):
        self.tokens = tokens
        self.pos = 0
        self.current_token = self.tokens[0] if self.tokens else Token(TokenType.EOF, 'EOF')

    def error(self, message):
        """Raises ParseError dengan posisi token saat ini."""
        raise ParseError(message, self.current_token.line, self.current_token.column)

    def advance(self):
        """Maju ke token berikutnya."""
        self.pos += 1
        if self.pos < len(self.tokens):
            self.current_token = self.tokens[self.pos]
        else:
            self.current_token = Token(TokenType.EOF, 'EOF', self.current_token.line, self.current_token.column)

    def peek(self, offset=1):
        """Melihat token ke depan tanpa mengonsumsi."""
        peek_pos = self.pos + offset
        if peek_pos < len(self.tokens):
            return self.tokens[peek_pos]
        return Token(TokenType.EOF, 'EOF')

    def check(self, token_type):
        """Cek apakah token saat ini bertipe tertentu."""
        return self.current_token.type == token_type

    def match(self, token_type):
        """Cocokkan dan konsumsi token jika tipenya sesuai."""
        if self.current_token.type == token_type:
            token = self.current_token
            self.advance()
            return token
        Diharapke = token_type
        found = self.current_token.type
        self.error(f"Diharapke '{expected}' tapi dapat '{found}' ('{self.current_token.value}')")

    def expect_newline_or_eof(self):
        """Setelah statement, pastikan ada EOF atau token yang memulai statement baru.
        Karena kita sudah filter NEWLINE, kita hanya lanjutkan jika token bukan NEWLINE/EOF."""
        # NEWLINE tokens sudah difilter, jadi kita hanya perlu cek struktur
        pass

    # === Production Rules ===

    def parse(self):
        """Entry point parsing. program = { statement } EOF"""
        statements = []
        while not self.check(TokenType.EOF):
            stmt = self.parse_statement()
            if stmt is not None:
                statements.append(stmt)

        if not statements:
            # Program kosong
            pass

        return Program(statements, line=1, column=1)

    def parse_statement(self):
        """Parse satu statement.

        statement = variable_declaration
                  | assignment
                  | if_statement
                  | while_statement
                  | io_statement
                  | block
        """
        token = self.current_token

        # Variable declaration: buat IDENTIFIER = expression
        if self.check(TokenType.BUAT):
            return self.parse_var_decl()

        # If statement: kalu expression block [ laen block ]
        if self.check(TokenType.KALU):
            return self.parse_if_statement()

        # While statement: selamo expression block
        if self.check(TokenType.SELAMO):
            return self.parse_while_statement()

        # I/O statements: tulis ... | masukke ...
        if self.check(TokenType.TULIS):
            return self.parse_print_statement()
        if self.check(TokenType.MASUKKE):
            return self.parse_input_statement()

        # BLOCK: { ... }
        if self.check(TokenType.LBRACE):
            return self.parse_block()

        # Assignment: IDENTIFIER = expression
        if self.check(TokenType.IDENTIFIER):
            return self.parse_assignment_or_expr()

        # Jika tidak cocok, error
        self.error(f"Token Dak Diduga '{token.value}'")

    def parse_var_decl(self):
        """parse variable_declaration = 'buat' IDENTIFIER '=' expression"""
        token = self.current_token
        start_line = token.line
        start_col = token.column

        self.match(TokenType.BUAT)
        id_token = self.match(TokenType.IDENTIFIER)
        self.match(TokenType.ASSIGN)
        value = self.parse_expression()

        return VarDecl(id_token.value, value, start_line, start_col)

    def parse_assignment_or_expr(self):
        """Parse assignment (IDENTIFIER '=' expression) atau fallback."""
        token = self.current_token
        start_line = token.line
        start_col = token.column

        id_token = self.match(TokenType.IDENTIFIER)

        if self.check(TokenType.ASSIGN):
            self.advance()  # consume '='
            value = self.parse_expression()
            return Assignment(id_token.value, value, start_line, start_col)
        else:
            # Ini adalah ekspresi tunggal (misal referensi variable)
            # Tapi dalam grammar kita, ini tidak valid sebagai statement.
            # Namun kita kembalikan sebagai identifier untuk fleksibilitas.
            self.error(f"Diharapke assignment '=' sesudah identifier")

    def parse_if_statement(self):
        """parse if_statement = 'kalu' expression block [ 'laen' block ]"""
        token = self.current_token
        start_line = token.line
        start_col = token.column

        self.match(TokenType.KALU)
        condition = self.parse_expression()
        then_branch = self.parse_block()

        else_branch = None
        if self.check(TokenType.LAEN):
            self.advance()  # consume 'laen'
            else_branch = self.parse_block()

        return IfStatement(condition, then_branch, else_branch, start_line, start_col)

    def parse_while_statement(self):
        """parse while_statement = 'selamo' expression block"""
        token = self.current_token
        start_line = token.line
        start_col = token.column

        self.match(TokenType.SELAMO)
        condition = self.parse_expression()
        body = self.parse_block()

        return WhileStatement(condition, body, start_line, start_col)

    def parse_print_statement(self):
        """parse io_statement = 'tulis' (expression | STRING)"""
        token = self.current_token
        start_line = token.line
        start_col = token.column

        self.match(TokenType.TULIS)
        expr = self.parse_expression()
        return PrintStatement(expr, start_line, start_col)

    def parse_input_statement(self):
        """parse io_statement = 'masukke' IDENTIFIER"""
        token = self.current_token
        start_line = token.line
        start_col = token.column

        self.match(TokenType.MASUKKE)
        id_token = self.match(TokenType.IDENTIFIER)
        return InputStatement(id_token.value, start_line, start_col)

    def parse_block(self):
        """parse block = '{' { statement } '}'"""
        token = self.current_token
        start_line = token.line
        start_col = token.column

        self.match(TokenType.LBRACE)
        statements = []
        while not self.check(TokenType.RBRACE) and not self.check(TokenType.EOF):
            stmt = self.parse_statement()
            if stmt is not None:
                statements.append(stmt)

        self.match(TokenType.RBRACE)
        return Block(statements, start_line, start_col)

    # === Expression Parsing (Precedence Climbing) ===

    def parse_expression(self):
        """expression = or_expr"""
        return self.parse_or_expr()

    def parse_or_expr(self):
        """or_expr = and_expr { '||' and_expr }"""
        left = self.parse_and_expr()

        while self.check(TokenType.OR):
            op_token = self.current_token
            self.advance()
            right = self.parse_and_expr()
            left = BinaryOp(left, op_token.value, right, op_token.line, op_token.column)

        return left

    def parse_and_expr(self):
        """and_expr = comparison { '&&' comparison }"""
        left = self.parse_comparison()

        while self.check(TokenType.AND):
            op_token = self.current_token
            self.advance()
            right = self.parse_comparison()
            left = BinaryOp(left, op_token.value, right, op_token.line, op_token.column)

        return left

    def parse_comparison(self):
        """comparison = addition { ('==' | '!=' | '>' | '<' | '>=' | '<=') addition }"""
        left = self.parse_addition()

        while self.check(TokenType.EQ) or self.check(TokenType.NEQ) or \
              self.check(TokenType.GT) or self.check(TokenType.LT) or \
              self.check(TokenType.GTE) or self.check(TokenType.LTE):
            op_token = self.current_token
            self.advance()
            right = self.parse_addition()
            left = BinaryOp(left, op_token.value, right, op_token.line, op_token.column)

        return left

    def parse_addition(self):
        """addition = term { ('+' | '-') term }"""
        left = self.parse_term()

        while self.check(TokenType.PLUS) or self.check(TokenType.MINUS):
            op_token = self.current_token
            self.advance()
            right = self.parse_term()
            left = BinaryOp(left, op_token.value, right, op_token.line, op_token.column)

        return left

    def parse_term(self):
        """term = factor { ('*' | '/') factor }"""
        left = self.parse_factor()

        while self.check(TokenType.MUL) or self.check(TokenType.DIV):
            op_token = self.current_token
            self.advance()
            right = self.parse_factor()
            left = BinaryOp(left, op_token.value, right, op_token.line, op_token.column)

        return left

    def parse_factor(self):
        """factor = '(' expression ')'
                 | NUMBER
                 | STRING
                 | 'bena' | 'salah'
                 | IDENTIFIER
                 | ('+' | '-') factor
        """
        token = self.current_token
        line = token.line
        col = token.column

        # Unary plus/minus
        if self.check(TokenType.PLUS) or self.check(TokenType.MINUS):
            op_token = self.current_token
            self.advance()
            operand = self.parse_factor()
            return UnaryOp(op_token.value, operand, line, col)

        # Parenthesized expression
        if self.check(TokenType.LPAREN):
            self.advance()
            expr = self.parse_expression()
            self.match(TokenType.RPAREN)
            return expr

        # Number literal
        if self.check(TokenType.NUMBER):
            self.advance()
            return NumberLiteral(token.value, line, col)

        # String literal
        if self.check(TokenType.STRING):
            self.advance()
            return StringLiteral(token.value, line, col)

        # Boolean literals
        if self.check(TokenType.BENA):
            self.advance()
            return BooleanLiteral(True, line, col)
        if self.check(TokenType.SALAH):
            self.advance()
            return BooleanLiteral(False, line, col)

        # Identifier
        if self.check(TokenType.IDENTIFIER):
            self.advance()
            return Identifier(token.value, line, col)

        self.error(f"Token Dak Diduga '{token.value}' di ekspresi")


def main():
    """Testing parser secara langsung."""
    import sys
    from src.lexer import Lexer

    if len(sys.argv) > 1:
        with open(sys.argv[1], 'r', encoding='utf-8') as f:
            source = f.read()
    else:
        source = """
buat x = 10
tulis x
"""

    lexer = Lexer(source)
    try:
        tokens = lexer.tokenize()
        print("Tokens:")
        for tok in tokens:
            print(f"  {tok}")

        parser = Parser(tokens)
        ast = parser.parse()
        print(f"\nAST:\n{ast}")
        print_ast(ast, 0)

    except (LexicalError, ParseError) as e:
        print(f"Error: {e}")


def print_ast(node, indent=0):
    """Utility untuk print AST tree."""
    prefix = "  " * indent
    if hasattr(node, 'statements') and node.node_type.name in ('PROGRAM', 'BLOCK'):
        print(f"{prefix}{node.node_type.name}:")
        for stmt in node.statements:
            print_ast(stmt, indent + 1)
    elif node.node_type.name == 'VAR_DECL':
        print(f"{prefix}VAR_DECL: {node.name} =")
        print_ast(node.value, indent + 1)
    elif node.node_type.name == 'ASSIGNMENT':
        print(f"{prefix}ASSIGNMENT: {node.name} =")
        print_ast(node.value, indent + 1)
    elif node.node_type.name == 'IF_STATEMENT':
        print(f"{prefix}IF:")
        print_ast(node.condition, indent + 1)
        print(f"{prefix}THEN:")
        print_ast(node.then_branch, indent + 1)
        if node.else_branch:
            print(f"{prefix}ELSE:")
            print_ast(node.else_branch, indent + 1)
    elif node.node_type.name == 'WHILE_STATEMENT':
        print(f"{prefix}WHILE:")
        print_ast(node.condition, indent + 1)
        print(f"{prefix}BODY:")
        print_ast(node.body, indent + 1)
    elif node.node_type.name == 'PRINT_STATEMENT':
        print(f"{prefix}PRINT:")
        print_ast(node.expression, indent + 1)
    elif node.node_type.name == 'INPUT_STATEMENT':
        print(f"{prefix}INPUT: {node.name}")
    elif node.node_type.name == 'BINARY_OP':
        print(f"{prefix}BINARY_OP ({node.operator}):")
        print_ast(node.left, indent + 1)
        print_ast(node.right, indent + 1)
    elif node.node_type.name == 'UNARY_OP':
        print(f"{prefix}UNARY_OP ({node.operator}):")
        print_ast(node.operand, indent + 1)
    elif node.node_type.name == 'NUMBER_LITERAL':
        print(f"{prefix}NUMBER: {node.value}")
    elif node.node_type.name == 'STRING_LITERAL':
        print(f"{prefix}STRING: '{node.value}'")
    elif node.node_type.name == 'BOOLEAN_LITERAL':
        print(f"{prefix}BOOLEAN: {node.value}")
    elif node.node_type.name == 'IDENTIFIER':
        print(f"{prefix}ID: {node.name}")
    else:
        print(f"{prefix}{node}")


if __name__ == '__main__':
    main()
