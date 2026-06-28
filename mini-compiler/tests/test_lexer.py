# Test Suite for Lexer (Bahasa Palembang Compiler)
# Run with: python -m pytest tests/test_lexer.py -v

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.lexer import Lexer, TokenType, LexerError


def test_empty_program():
    """Test program kosong."""
    lexer = Lexer("")
    tokens = lexer.tokenize()
    assert len(tokens) == 1
    assert tokens[0].type == TokenType.EOF


def test_simple_print():
    """Test print statement."""
    lexer = Lexer('tulis "Halo"')
    tokens = lexer.tokenize()
    assert len(tokens) >= 3
    assert tokens[0].type == TokenType.TULIS
    assert tokens[1].type == TokenType.STRING
    assert tokens[1].value == "Halo"
    assert tokens[-1].type == TokenType.EOF


def test_variable_declaration():
    """Test deklarasi variabel."""
    lexer = Lexer("buat x = 42")
    tokens = lexer.tokenize()

    assert tokens[0].type == TokenType.BUAT
    assert tokens[1].type == TokenType.IDENTIFIER
    assert tokens[1].value == "x"
    assert tokens[2].type == TokenType.ASSIGN
    assert tokens[3].type == TokenType.NUMBER
    assert tokens[3].value == 42


def test_all_keywords():
    """Test semua keyword."""
    source = "buat tulis masukke kalu laen selamo bena salah"
    lexer = Lexer(source)
    tokens = lexer.tokenize()

    # Filter out EOF
    tokens = [t for t in tokens if t.type != TokenType.EOF]

    expected = [
        TokenType.BUAT, TokenType.TULIS, TokenType.MASUKKE,
        TokenType.KALU, TokenType.LAEN, TokenType.SELAMO,
        TokenType.BENA, TokenType.SALAH
    ]

    assert len(tokens) == len(expected)
    for token, expected_type in zip(tokens, expected):
        assert token.type == expected_type


def test_arithmetic_operators():
    """Test operator aritmatika."""
    lexer = Lexer("+ - * /")
    tokens = [t for t in lexer.tokenize() if t.type != TokenType.EOF]

    expected = [TokenType.PLUS, TokenType.MINUS, TokenType.MUL, TokenType.DIV]
    assert len(tokens) == len(expected)
    for token, expected_type in zip(tokens, expected):
        assert token.type == expected_type


def test_comparison_operators():
    """Test operator perbandingan."""
    lexer = Lexer("== != > < >= <=")
    tokens = [t for t in lexer.tokenize() if t.type != TokenType.EOF]

    expected = [TokenType.EQ, TokenType.NEQ, TokenType.GT, TokenType.LT, TokenType.GTE, TokenType.LTE]
    assert len(tokens) == len(expected)
    for token, expected_type in zip(tokens, expected):
        assert token.type == expected_type


def test_logical_operators():
    """Test operator logika."""
    lexer = Lexer("&& ||")
    tokens = [t for t in lexer.tokenize() if t.type != TokenType.EOF]

    expected = [TokenType.AND, TokenType.OR]
    assert len(tokens) == len(expected)
    for token, expected_type in zip(tokens, expected):
        assert token.type == expected_type


def test_string_literal():
    """Test literal string."""
    lexer = Lexer('"Hello World"')
    tokens = [t for t in lexer.tokenize() if t.type != TokenType.EOF]

    assert len(tokens) == 1
    assert tokens[0].type == TokenType.STRING
    assert tokens[0].value == "Hello World"


def test_string_with_escape():
    """Test string dengan escape character."""
    lexer = Lexer('"Hello\\nWorld"')
    tokens = [t for t in lexer.tokenize() if t.type != TokenType.EOF]
    assert tokens[0].value == "Hello\nWorld"


def test_number():
    """Test literal angka."""
    lexer = Lexer("12345")
    tokens = [t for t in lexer.tokenize() if t.type != TokenType.EOF]

    assert len(tokens) == 1
    assert tokens[0].type == TokenType.NUMBER
    assert tokens[0].value == 12345


def test_identifier():
    """Test identifier."""
    lexer = Lexer("nama_variabel_123")
    tokens = [t for t in lexer.tokenize() if t.type != TokenType.EOF]

    assert len(tokens) == 1
    assert tokens[0].type == TokenType.IDENTIFIER
    assert tokens[0].value == "nama_variabel_123"


def test_braces_and_parens():
    """Test kurung kurawal dan kurung biasa."""
    lexer = Lexer("{ } ( )")
    tokens = [t for t in lexer.tokenize() if t.type != TokenType.EOF]

    expected = [TokenType.LBRACE, TokenType.RBRACE, TokenType.LPAREN, TokenType.RPAREN]
    assert len(tokens) == len(expected)
    for token, expected_type in zip(tokens, expected):
        assert token.type == expected_type


def test_comment_ignored():
    """Test komentar diabaikan."""
    source = """
    // Ini komentar
    tulis "halo"
    """
    lexer = Lexer(source)
    tokens = [t for t in lexer.tokenize() if t.type != TokenType.EOF]

    # Harusnya cuma TULIS, STRING
    assert len(tokens) == 2
    assert tokens[0].type == TokenType.TULIS
    assert tokens[1].type == TokenType.STRING


def test_unknown_character():
    """Test karakter tidak dikenal."""
    lexer = Lexer("tulis @")
    try:
        tokens = lexer.tokenize()
        assert False, "Should have raised LexerError"
    except LexerError as e:
        assert "Unknown character" in str(e)


def test_unterminated_string():
    """Test string tidak ditutup."""
    lexer = Lexer('tulis "Halo')
    try:
        tokens = lexer.tokenize()
        assert False, "Should have raised LexerError"
    except LexerError as e:
        assert "Unterminated string" in str(e)


def test_multiple_statements():
    """Test multiple statements."""
    source = """
    buat x = 10
    buat y = 20
    tulis x + y
    """
    lexer = Lexer(source)
    tokens = lexer.tokenize()

    # Filter EOF
    tokens = [t for t in tokens if t.type != TokenType.EOF]

    # Should have: BUAT, ID(x), ASSIGN, NUM(10), BUAT, ID(y), ASSIGN, NUM(20), TULIS, ID(x), PLUS, ID(y)
    assert len(tokens) == 12
    assert tokens[0].type == TokenType.BUAT
    assert tokens[3].value == 10
    assert tokens[4].type == TokenType.BUAT
    assert tokens[8].type == TokenType.TULIS


def test_line_numbers():
    """Test pelacakan nomor baris."""
    source = 'buat x = 1\ntulis "halo"'
    lexer = Lexer(source)
    tokens = [t for t in lexer.tokenize() if t.type != TokenType.EOF]

    # First line tokens should have line=1
    assert tokens[0].line == 1  # buat
    assert tokens[1].line == 1  # x
    assert tokens[2].line == 1  # =

    # Find TULIS token, should be on line 2
    for t in tokens:
        if t.type == TokenType.TULIS:
            assert t.line == 2, f"Expected TULIS on line 2, got line {t.line}"


def test_boolean_keywords():
    """Test keyword boolean."""
    lexer = Lexer("bena salah")
    tokens = [t for t in lexer.tokenize() if t.type != TokenType.EOF]

    assert tokens[0].type == TokenType.BENA
    assert tokens[1].type == TokenType.SALAH


if __name__ == '__main__':
    # Run all tests manually
    test_functions = [
        test_empty_program,
        test_simple_print,
        test_variable_declaration,
        test_all_keywords,
        test_arithmetic_operators,
        test_comparison_operators,
        test_logical_operators,
        test_string_literal,
        test_string_with_escape,
        test_number,
        test_identifier,
        test_braces_and_parens,
        test_comment_ignored,
        test_unknown_character,
        test_unterminated_string,
        test_multiple_statements,
        test_line_numbers,
        test_boolean_keywords,
    ]

    passed = 0
    failed = 0
    for test_fn in test_functions:
        try:
            test_fn()
            print(f"✅ {test_fn.__name__}")
            passed += 1
        except Exception as e:
            print(f"❌ {test_fn.__name__}: {e}")
            failed += 1

    print(f"\n{'='*40}")
    print(f"Total: {passed + failed}, Passed: {passed}, Failed: {failed}")
