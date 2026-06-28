# Mini Compiler Bahasa Palembang - Semantic Analyzer
# Mata Kuliah: Teknik Kompilasi
#
# Fungsi: Melakukan semantic checking pada AST:
#   - Cek deklarasi variabel ganda
#   - Cek variabel yang belum dideklarasikan
#   - Type checking untuk operasi

from src.ast_nodes import (
    Program, VarDecl, Assignment, IfStatement, WhileStatement,
    PrintStatement, InputStatement, BinaryOp, UnaryOp,
    NumberLiteral, StringLiteral, BooleanLiteral, Identifier, Block,
    NodeType
)


class SemanticError(Exception):
    """Exception untuk error semantik."""

    def __init__(self, message, line=1, column=1):
        self.line = line
        self.column = column
        self.message = f"[EROR SEMANTIK] Baris {line}:{column} - {message}"
        super().__init__(self.message)


class SymbolInfo:
    """Informasi tentang sebuah simbol / variabel."""

    def __init__(self, name, var_type, line=1, column=1):
        self.name = name
        self.var_type = var_type  # 'integer', 'string', 'boolean', 'unknown'
        self.declared_at = (line, column)

    def __repr__(self):
        return f"SymbolInfo('{self.name}', {self.var_type})"


class SymbolTable:
    """Symbol table untuk melacak variabel dan tipenya."""

    def __init__(self):
        self.scopes = [{}]  # Stack of scopes

    def enter_scope(self):
        """Masuk ke scope baru."""
        self.scopes.append({})

    def exit_scope(self):
        """Keluar dari scope saat ini."""
        if len(self.scopes) > 1:
            self.scopes.pop()

    def declare(self, name, var_type, line=1, column=1):
        """Deklarasikan variabel di scope saat ini."""
        current_scope = self.scopes[-1]
        if name in current_scope:
            raise SemanticError(
                f"Variable '{name}' udah di deklarasi", line, column
            )
        current_scope[name] = SymbolInfo(name, var_type, line, column)

    def lookup(self, name, line=1, column=1):
        """Cari variabel di semua scope (saat ini dan outer)."""
        for scope in reversed(self.scopes):
            if name in scope:
                return scope[name]
        return None

    def resolve(self, name, line=1, column=1):
        """Cari variabel, raise error jika tidak ditemukan."""
        symbol = self.lookup(name, line, column)
        if symbol is None:
            raise SemanticError(
                f"Variable '{name}' dak dikenal", line, column
            )
        return symbol

    def get_type(self, name, line=1, column=1):
        """Dapatkan tipe dari variabel."""
        symbol = self.resolve(name, line, column)
        return symbol.var_type

    def set_type(self, name, var_type, line=1, column=1):
        """Update tipe variabel (misal setelah assignment)."""
        symbol = self.resolve(name, line, column)
        symbol.var_type = var_type


class SemanticAnalyzer:
    """Semantic Analyzer untuk AST Bahasa Palembang."""

    def __init__(self):
        self.symbol_table = SymbolTable()
        self.errors = []

    def analyze(self, node):
        """Entry point analisis semantik."""
        try:
            self.visit(node)
        except SemanticError as e:
            self.errors.append(str(e))
            raise
        return self.errors

    def visit(self, node):
        """Visitor pattern untuk mengunjungi node AST."""
        if node is None:
            return 'void'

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
            return 'integer'
        elif node_type == NodeType.STRING_LITERAL:
            return 'string'
        elif node_type == NodeType.BOOLEAN_LITERAL:
            return 'boolean'
        elif node_type == NodeType.IDENTIFIER:
            return self.visit_identifier(node)
        else:
            raise SemanticError(f"Tipe node dak dikenal: {node_type}", node.line, node.column)

    def visit_program(self, node):
        """Visit program node."""
        for stmt in node.statements:
            self.visit(stmt)
        return 'void'

    def visit_block(self, node):
        """Visit block node - buka scope baru."""
        self.symbol_table.enter_scope()
        for stmt in node.statements:
            self.visit(stmt)
        self.symbol_table.exit_scope()
        return 'void'

    def visit_var_decl(self, node):
        """Visit variable declaration node."""
        # Evaluasi nilai untuk dapatkan tipenya
        value_type = self.visit(node.value)

        # Deklarasikan variabel
        self.symbol_table.declare(node.name, value_type, node.line, node.column)
        return 'void'

    def visit_assignment(self, node):
        """Visit assignment node."""
        # Cek apakah variabel sudah dideklarasikan
        existing = self.symbol_table.lookup(node.name, node.line, node.column)
        if existing is None:
            # Dalam bahasa kami, assignment tanpa deklarasi sebelumnya tidak diizinkan
            raise SemanticError(
                f"Variable '{node.name}' dak dikenal. Gunake 'buat' kate deklarasi duluan.",
                node.line, node.column
            )

        # Evaluasi tipe nilai
        value_type = self.visit(node.value)

        # Update tipe variabel
        self.symbol_table.set_type(node.name, value_type, node.line, node.column)
        return 'void'

    def visit_if_statement(self, node):
        """Visit if statement node."""
        condition_type = self.visit(node.condition)

        # Kondisi harus boolean
        if condition_type not in ('boolean', 'integer'):
            raise SemanticError(
                f"Kondisi kalu harus boolean atau integer, dapat '{condition_type}'",
                node.condition.line, node.condition.column
            )

        self.visit(node.then_branch)
        if node.else_branch:
            self.visit(node.else_branch)

        return 'void'

    def visit_while_statement(self, node):
        """Visit while statement node."""
        condition_type = self.visit(node.condition)

        # Kondisi harus boolean
        if condition_type not in ('boolean', 'integer'):
            raise SemanticError(
                f"Kondisi selamo harus boolean atau integer, dapat '{condition_type}'",
                node.condition.line, node.condition.column
            )

        self.visit(node.body)
        return 'void'

    def visit_print_statement(self, node):
        """Visit print statement node."""
        self.visit(node.expression)
        return 'void'

    def visit_input_statement(self, node):
        """Visit input statement node."""
        existing = self.symbol_table.lookup(node.name, node.line, node.column)
        if existing is None:
            raise SemanticError(
                f"Variable '{node.name}' dak dikenal. Gunake 'buat' kate deklarasi duluan.",
                node.line, node.column
            )
        # Input menghasilkan string
        self.symbol_table.set_type(node.name, 'string', node.line, node.column)
        return 'void'

    def visit_binary_op(self, node):
        """Visit binary operation node."""
        left_type = self.visit(node.left)
        right_type = self.visit(node.right)

        op = node.operator

        # Operasi aritmatika
        if op in ('+', '-', '*', '/'):
            if left_type == 'string' and right_type == 'string' and op == '+':
                return 'string'  # Concatenation
            if left_type in ('integer', 'number') and right_type in ('integer', 'number'):
                return 'integer'
            # Coba konversi jika salah satu integer dan lainnya string (coercion)
            if left_type == 'string' or right_type == 'string':
                # Di Python string + number diperbolehkan, tapi mari kita strict
                if op == '+':
                    # String concatenation: jika salah satu string, hasilnya string
                    return 'string'
                raise SemanticError(
                    f"Dak bisa ngerjake '{op}' ke '{left_type}' dan '{right_type}'",
                    node.line, node.column
                )
            raise SemanticError(
                f"Dak bisa ngerjake '{op}' ke '{left_type}' dan '{right_type}'",
                node.line, node.column
            )

        # Operasi perbandingan
        if op in ('==', '!=', '>', '<', '>=', '<='):
            if left_type == right_type or \
               (left_type in ('integer', 'number') and right_type in ('integer', 'number')):
                return 'boolean'
            raise SemanticError(
                f"Dak bisa mbandingke '{left_type}' samo '{right_type}'",
                node.line, node.column
            )

        # Operasi logika
        if op in ('&&', '||'):
            if left_type == 'boolean' and right_type == 'boolean':
                return 'boolean'
            raise SemanticError(
                f"Dak bisa ngelakuke '{op}' ke '{left_type}' dan '{right_type}'",
                node.line, node.column
            )

        raise SemanticError(f"Operator dak dikenal '{op}'", node.line, node.column)

    def visit_unary_op(self, node):
        """Visit unary operation node."""
        operand_type = self.visit(node.operand)

        if node.operator == '-':
            if operand_type in ('integer', 'number'):
                return 'integer'
            raise SemanticError(
                f"Dak bisa ngelakuke unary minus ke '{operand_type}'",
                node.line, node.column
            )
        elif node.operator == '+':
            if operand_type in ('integer', 'number'):
                return 'integer'
            raise SemanticError(
                f"Dak bisa ngelakuke unary plus ke '{operand_type}'",
                node.line, node.column
            )

        return operand_type

    def visit_identifier(self, node):
        """Visit identifier node - cek apakah variabel dideklarasikan."""
        symbol = self.symbol_table.resolve(node.name, node.line, node.column)
        return symbol.var_type


def main():
    """Testing semantic analyzer."""
    import sys
    from src.lexer import Lexer
    from src.parser import Parser, ParseError

    if len(sys.argv) > 1:
        with open(sys.argv[1], 'r', encoding='utf-8') as f:
            source = f.read()
    else:
        source = """
buat x = 10
buat y = 20
buat z = x + y
tulis z
"""

    lexer = Lexer(source)
    try:
        tokens = lexer.tokenize()
        parser = Parser(tokens)
        ast = parser.parse()

        analyzer = SemanticAnalyzer()
        analyzer.analyze(ast)
        print("Semantic analysis: OK")

        # Print symbol table
        print("\nSymbol Table:")
        for scope_idx, scope in enumerate(analyzer.symbol_table.scopes):
            print(f"  Scope {scope_idx}:")
            for name, info in scope.items():
                print(f"    {info}")

    except (LexicalError, ParseError, SemanticError) as e:
        print(f"Error: {e}")


if __name__ == '__main__':
    main()
