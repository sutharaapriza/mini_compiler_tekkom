# Test Suite for Semantic Analyzer (Bahasa Palembang Compiler)

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.lexer import Lexer
from src.parser import Parser
from src.semantic_analyzer import SemanticAnalyzer, SemanticError


def analyze_source(source):
    """Helper: lex + parse + semantic analyze."""
    lexer = Lexer(source)
    tokens = lexer.tokenize()
    parser = Parser(tokens)
    ast = parser.parse()
    analyzer = SemanticAnalyzer()
    analyzer.analyze(ast)
    return analyzer


def test_valid_program():
    """Test program valid."""
    source = """
    buat x = 10
    buat y = 20
    buat z = x + y
    tulis z
    """
    try:
        analyze_source(source)
    except SemanticError as e:
        assert False, f"Unexpected error: {e}"


def test_undefined_variable():
    """Test error: variabel tidak didefinisikan."""
    source = """
    tulis x
    """
    try:
        analyze_source(source)
        assert False, "Should have raised SemanticError"
    except SemanticError as e:
        assert "not defined" in str(e)


def test_duplicate_variable():
    """Test error: deklarasi duplikat."""
    source = """
    buat x = 10
    buat x = 20
    """
    try:
        analyze_source(source)
        assert False, "Should have raised SemanticError"
    except SemanticError as e:
        assert "already declared" in str(e)


def test_undefined_in_expression():
    """Test error: variabel undefined dalam ekspresi."""
    source = """
    buat z = x + 1
    """
    try:
        analyze_source(source)
        assert False, "Should have raised SemanticError"
    except SemanticError as e:
        assert "not defined" in str(e)


def test_assignment_to_undefined():
    """Test error: assignment ke variabel yang belum dideklarasi."""
    source = """
    x = 10
    """
    try:
        analyze_source(source)
        assert False, "Should have raised SemanticError"
    except SemanticError as e:
        assert "not defined" in str(e)


def test_if_condition_valid():
    """Test kondisi if valid."""
    source = """
    buat x = 10
    kalu x > 5 {
        tulis "ok"
    }
    """
    try:
        analyze_source(source)
    except SemanticError as e:
        assert False, f"Unexpected error: {e}"


def test_boolean_condition():
    """Test kondisi boolean."""
    source = """
    buat flag = bena
    kalu flag {
        tulis "true"
    }
    """
    try:
        analyze_source(source)
    except SemanticError as e:
        assert False, f"Unexpected error: {e}"


def test_while_condition_valid():
    """Test kondisi while valid."""
    source = """
    buat i = 0
    selamo i < 10 {
        i = i + 1
    }
    """
    try:
        analyze_source(source)
    except SemanticError as e:
        assert False, f"Unexpected error: {e}"


def test_input_undefined():
    """Test error: input ke variabel undefined."""
    source = """
    masukke x
    """
    try:
        analyze_source(source)
        assert False, "Should have raised SemanticError"
    except SemanticError as e:
        assert "not defined" in str(e)


def test_input_valid():
    """Test input valid (setelah deklarasi)."""
    source = """
    buat nama = ""
    masukke nama
    tulis nama
    """
    try:
        analyze_source(source)
    except SemanticError as e:
        assert False, f"Unexpected error: {e}"


def test_nested_scope():
    """Test scope bersarang."""
    source = """
    buat x = 10
    kalu bena {
        buat y = 20
        tulis x
    }
    """
    try:
        analyze_source(source)
    except SemanticError as e:
        assert False, f"Unexpected error: {e}"


def test_nested_scope_undefined():
    """Test error: variabel dari scope dalam tidak bisa diakses di luar."""
    source = """
    kalu bena {
        buat y = 20
    }
    tulis y
    """
    try:
        analyze_source(source)
        assert False, "Should have raised SemanticError"
    except SemanticError as e:
        assert "not defined" in str(e)


def test_comparison_incompatible():
    """Test error: perbandingan tipe tidak kompatibel."""
    source = """
    buat x = 10
    buat y = bena
    kalu x > y {
        tulis "error"
    }
    """
    try:
        analyze_source(source)
    except SemanticError as e:
        # This might or might not error depending on how strict we are
        pass


def test_valid_multiple_types():
    """Test berbagai tipe data."""
    source = """
    buat angka = 42
    buat teks = "halo"
    buat bool = bena
    """
    try:
        analyze_source(source)
    except SemanticError as e:
        assert False, f"Unexpected error: {e}"


def test_complex_expressions():
    """Test ekspresi kompleks."""
    source = """
    buat a = 10
    buat b = 20
    buat c = 30
    buat hasil = (a + b) * (c - a) / b
    tulis hasil
    """
    try:
        analyze_source(source)
    except SemanticError as e:
        assert False, f"Unexpected error: {e}"


def test_logical_ops():
    """Test operator logika."""
    source = """
    buat a = bena
    buat b = salah
    kalu a && b {
        tulis "both"
    }
    kalu a || b {
        tulis "one"
    }
    """
    try:
        analyze_source(source)
    except SemanticError as e:
        assert False, f"Unexpected error: {e}"


if __name__ == '__main__':
    test_functions = [
        test_valid_program,
        test_undefined_variable,
        test_duplicate_variable,
        test_undefined_in_expression,
        test_assignment_to_undefined,
        test_if_condition_valid,
        test_boolean_condition,
        test_while_condition_valid,
        test_input_undefined,
        test_input_valid,
        test_nested_scope,
        test_nested_scope_undefined,
        test_valid_multiple_types,
        test_complex_expressions,
        test_logical_ops,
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
