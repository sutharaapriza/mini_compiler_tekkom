# Test Suite for Parser (Bahasa Palembang Compiler)

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.lexer import Lexer
from src.parser import Parser, ParseError
from src.ast_nodes import (
    Program, VarDecl, Assignment, IfStatement, WhileStatement,
    PrintStatement, InputStatement, BinaryOp, UnaryOp,
    NumberLiteral, StringLiteral, BooleanLiteral, Identifier, Block,
    NodeType
)


def parse_source(source):
    """Helper: parse source code and return AST."""
    lexer = Lexer(source)
    tokens = lexer.tokenize()
    parser = Parser(tokens)
    return parser.parse()


def test_empty_program():
    """Test program kosong."""
    ast = parse_source("")
    assert isinstance(ast, Program)
    assert len(ast.statements) == 0


def test_var_decl():
    """Test deklarasi variabel."""
    ast = parse_source("buat x = 42")
    assert len(ast.statements) == 1
    stmt = ast.statements[0]
    assert isinstance(stmt, VarDecl)
    assert stmt.name == "x"
    assert isinstance(stmt.value, NumberLiteral)
    assert stmt.value.value == 42


def test_var_decl_string():
    """Test deklarasi variabel string."""
    ast = parse_source('buat nama = "Budi"')
    stmt = ast.statements[0]
    assert isinstance(stmt, VarDecl)
    assert isinstance(stmt.value, StringLiteral)
    assert stmt.value.value == "Budi"


def test_var_decl_boolean():
    """Test deklarasi variabel boolean."""
    ast = parse_source("buat lulus = bena")
    stmt = ast.statements[0]
    assert isinstance(stmt.value, BooleanLiteral)
    assert stmt.value.value is True

    ast2 = parse_source("buat remedi = salah")
    assert ast2.statements[0].value.value is False


def test_assignment():
    """Test assignment."""
    ast = parse_source("x = 10")
    stmt = ast.statements[0]
    assert isinstance(stmt, Assignment)
    assert stmt.name == "x"


def test_print_string():
    """Test print string."""
    ast = parse_source('tulis "Halo"')
    stmt = ast.statements[0]
    assert isinstance(stmt, PrintStatement)
    assert isinstance(stmt.expression, StringLiteral)


def test_print_expression():
    """Test print ekspresi."""
    ast = parse_source("tulis x + y")
    stmt = ast.statements[0]
    assert isinstance(stmt, PrintStatement)
    assert isinstance(stmt.expression, BinaryOp)
    assert stmt.expression.operator == "+"


def test_input_statement():
    """Test input statement."""
    ast = parse_source("masukke nama")
    stmt = ast.statements[0]
    assert isinstance(stmt, InputStatement)
    assert stmt.name == "nama"


def test_if_statement():
    """Test if statement."""
    ast = parse_source("kalu x > 5 { tulis x }")
    stmt = ast.statements[0]
    assert isinstance(stmt, IfStatement)
    assert stmt.else_branch is None
    assert isinstance(stmt.condition, BinaryOp)
    assert isinstance(stmt.then_branch, Block)


def test_if_else_statement():
    """Test if-else statement."""
    ast = parse_source("kalu x > 5 { tulis x } laen { tulis 0 }")
    stmt = ast.statements[0]
    assert isinstance(stmt, IfStatement)
    assert stmt.else_branch is not None
    assert isinstance(stmt.else_branch, Block)


def test_while_statement():
    """Test while statement."""
    ast = parse_source("selamo i < 10 { i = i + 1 }")
    stmt = ast.statements[0]
    assert isinstance(stmt, WhileStatement)
    assert isinstance(stmt.condition, BinaryOp)
    assert isinstance(stmt.body, Block)


def test_binary_ops():
    """Test berbagai operasi biner."""
    ops = ["+", "-", "*", "/", ">", "<", ">=", "<=", "==", "!=", "&&", "||"]
    for op in ops:
        source = f"buat x = 5 {op} 3"
        ast = parse_source(source)
        expr = ast.statements[0].value
        assert isinstance(expr, BinaryOp), f"Failed for {op}"
        assert expr.operator == op, f"Expected '{op}', got '{expr.operator}'"


def test_unary_minus():
    """Test unary minus."""
    ast = parse_source("buat x = -5")
    expr = ast.statements[0].value
    assert isinstance(expr, UnaryOp)
    assert expr.operator == "-"


def test_parentheses():
    """Test ekspresi dalam kurung."""
    ast = parse_source("buat x = (1 + 2) * 3")
    expr = ast.statements[0].value
    assert isinstance(expr, BinaryOp)
    assert expr.operator == "*"
    assert isinstance(expr.left, BinaryOp)
    assert expr.left.operator == "+"


def test_operator_precedence():
    """Test precedence: * lebih tinggi dari +."""
    ast = parse_source("buat x = 1 + 2 * 3")
    expr = ast.statements[0].value
    # Harusnya: 1 + (2 * 3)
    assert isinstance(expr, BinaryOp)
    assert expr.operator == "+"
    assert isinstance(expr.right, BinaryOp)
    assert expr.right.operator == "*"


def test_nested_if():
    """Test if bersarang."""
    source = """
    kalu x > 0 {
        kalu x > 10 {
            tulis "besar"
        }
    }
    """
    ast = parse_source(source)
    outer_if = ast.statements[0]
    assert isinstance(outer_if, IfStatement)
    inner_if = outer_if.then_branch.statements[0]
    assert isinstance(inner_if, IfStatement)


def test_nested_while():
    """Test while bersarang."""
    source = """
    selamo i < 10 {
        selamo j < 5 {
            j = j + 1
        }
        i = i + 1
    }
    """
    ast = parse_source(source)
    outer_while = ast.statements[0]
    assert isinstance(outer_while, WhileStatement)
    inner_while = outer_while.body.statements[0]
    assert isinstance(inner_while, WhileStatement)


def test_syntax_error_missing_rbrace():
    """Test error: kurung kurawal tidak ditutup."""
    try:
        parse_source("kalu x > 5 { tulis x ")
        assert False, "Should have raised ParseError"
    except ParseError as e:
        assert "Expected" in str(e)


def test_syntax_error_unexpected_token():
    """Test error: token tidak terduga."""
    try:
        parse_source("buat 123 = 10")
        assert False, "Should have raised ParseError"
    except ParseError as e:
        pass  # Expected error


def test_multiple_statements():
    """Test multiple statements."""
    source = """
    buat x = 10
    buat y = 20
    tulis x
    tulis y
    """
    ast = parse_source(source)
    assert len(ast.statements) == 4


def test_block_as_statement():
    """Test block sebagai statement (jarang, tapi valid)."""
    source = """
    {
        tulis "dalam blok"
    }
    """
    ast = parse_source(source)
    assert len(ast.statements) == 1
    assert isinstance(ast.statements[0], Block)


def test_complex_expression():
    """Test ekspresi kompleks."""
    source = "buat hasil = (a + b) * (c - d) / e"
    ast = parse_source(source)
    expr = ast.statements[0].value
    # ((a + b) * (c - d)) / e
    assert isinstance(expr, BinaryOp)
    assert expr.operator == "/"


if __name__ == '__main__':
    test_functions = [
        test_empty_program,
        test_var_decl,
        test_var_decl_string,
        test_var_decl_boolean,
        test_assignment,
        test_print_string,
        test_print_expression,
        test_input_statement,
        test_if_statement,
        test_if_else_statement,
        test_while_statement,
        test_binary_ops,
        test_unary_minus,
        test_parentheses,
        test_operator_precedence,
        test_nested_if,
        test_nested_while,
        test_syntax_error_missing_rbrace,
        test_syntax_error_unexpected_token,
        test_multiple_statements,
        test_block_as_statement,
        test_complex_expression,
    ]

    passed = 0
    failed = 0
    for test_fn in test_functions:
        try:
            test_fn()
            print(f"\u2705 {test_fn.__name__}")
            passed += 1
        except Exception as e:
            print(f"\u274c {test_fn.__name__}: {e}")
            failed += 1

    print(f"\n{'='*40}")
    print(f"Total: {passed + failed}, Passed: {passed}, Failed: {failed}")
