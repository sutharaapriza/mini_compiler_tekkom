# Mini Compiler Bahasa Palembang - Lexer (Lexical Analyzer)
# Mata Kuliah: Teknik Kompilasi
#
# Fungsi: Memecah kode sumber (.plg) menjadi token-token.

import re


# === Definisi Token ===
class TokenType:
    """Enum class untuk tipe-tipe token."""
    # Keywords
    BUAT = 'BUAT'            # buat
    TULIS = 'TULIS'          # tulis
    MASUKKE = 'MASUKKE'      # masukke
    KALU = 'KALU'            # kalu
    LAEN = 'LAEN'            # laen
    SELAMO = 'SELAMO'        # selamo
    BENA = 'BENA'            # bena (true)
    SALAH = 'SALAH'          # salah (false)

    # Identifier & Literals
    IDENTIFIER = 'IDENTIFIER'
    NUMBER = 'NUMBER'
    STRING = 'STRING'

    # Operators
    PLUS = 'PLUS'            # +
    MINUS = 'MINUS'          # -
    MUL = 'MUL'              # *
    DIV = 'DIV'              # /
    ASSIGN = 'ASSIGN'        # =
    EQ = 'EQ'                # ==
    NEQ = 'NEQ'              # !=
    GT = 'GT'                # >
    LT = 'LT'                # <
    GTE = 'GTE'              # >=
    LTE = 'LTE'              # <=
    AND = 'AND'              # &&
    OR = 'OR'                # ||

    # Punctuation
    LBRACE = 'LBRACE'        # {
    RBRACE = 'RBRACE'        # }
    LPAREN = 'LPAREN'        # (
    RPAREN = 'RPAREN'        # )

    # Special
    EOF = 'EOF'              # End of File
    NEWLINE = 'NEWLINE'      # Newline

    @classmethod
    def get_keyword(cls, word):
        """Cek apakah word adalah keyword. Return TokenType atau None."""
        keyword_map = {
            'buat': cls.BUAT,
            'tulis': cls.TULIS,
            'masukke': cls.MASUKKE,
            'kalu': cls.KALU,
            'laen': cls.LAEN,
            'selamo': cls.SELAMO,
            'bena': cls.BENA,
            'salah': cls.SALAH,
        }
        return keyword_map.get(word, None)


class Token:
    """Representasi sebuah token."""

    def __init__(self, token_type, value=None, line=1, column=1):
        self.type = token_type
        self.value = value if value is not None else token_type
        self.line = line
        self.column = column

    def __repr__(self):
        return f"Token({self.type}, '{self.value}', L{self.line}:C{self.column})"


class LexerError(Exception):
    """Exception untuk error lexical."""

    def __init__(self, message, line=1, column=1):
        self.line = line
        self.column = column
        self.message = f"[EROR LEKSIKAL] Baris {line}:{column} - {message}"
        super().__init__(self.message)


class Lexer:
    """Lexer / Tokenizer untuk Bahasa Palembang."""

    def __init__(self, source_code):
        # Strip UTF-8 BOM if present
        if source_code and source_code[0] == '﻿':
            source_code = source_code[1:]
        self.source = source_code
        self.pos = 0
        self.line = 1
        self.column = 1
        self.tokens = []
        self.current_char = self.source[0] if self.source else None

    def error(self, message):
        """Raises LexerError dengan posisi saat ini."""
        raise LexerError(message, self.line, self.column)

    def advance(self):
        """Maju ke karakter berikutnya."""
        if self.current_char == '\n':
            self.line += 1
            self.column = 0

        self.pos += 1
        self.column += 1

        if self.pos < len(self.source):
            self.current_char = self.source[self.pos]
        else:
            self.current_char = None

    def peek(self, offset=1):
        """Melihat karakter ke depan tanpa mengonsumsi."""
        peek_pos = self.pos + offset
        if peek_pos < len(self.source):
            return self.source[peek_pos]
        return None

    def skip_whitespace(self):
        """Melewati spasi, tab, dan whitespace lain (bukan newline)."""
        while self.current_char is not None and self.current_char in ' \t\r':
            self.advance()

    def skip_comment(self):
        """Melewati komentar single-line (// ...)."""
        if self.current_char == '/' and self.peek() == '/':
            while self.current_char is not None and self.current_char != '\n':
                self.advance()

    def read_number(self):
        """Membaca token angka integer."""
        result = ''
        start_line = self.line
        start_col = self.column

        while self.current_char is not None and self.current_char.isdigit():
            result += self.current_char
            self.advance()

        return Token(TokenType.NUMBER, int(result), start_line, start_col)

    def read_string(self):
        """Membaca token string literal (dalam tanda petik ganda)."""
        result = ''
        start_line = self.line
        start_col = self.column

        # Consume the opening quote
        self.advance()

        while self.current_char is not None and self.current_char != '"':
            if self.current_char == '\\':
                # Escape character handling
                self.advance()
                if self.current_char == 'n':
                    result += '\n'
                elif self.current_char == 't':
                    result += '\t'
                elif self.current_char == '"':
                    result += '"'
                elif self.current_char == '\\':
                    result += '\\'
                else:
                    result += self.current_char
            elif self.current_char == '\n':
                self.error("String dak berujung (kate baris)")
            else:
                result += self.current_char
            self.advance()

        if self.current_char is None:
            self.error("String dak berujung (akhir file)")

        # Consume the closing quote
        self.advance()

        return Token(TokenType.STRING, result, start_line, start_col)

    def read_identifier(self):
        """Membaca identifier atau keyword."""
        result = ''
        start_line = self.line
        start_col = self.column

        while self.current_char is not None and (self.current_char.isalnum() or self.current_char == '_'):
            result += self.current_char
            self.advance()

        # Cek apakah ini keyword
        keyword_type = TokenType.get_keyword(result)
        if keyword_type:
            return Token(keyword_type, result, start_line, start_col)
        else:
            return Token(TokenType.IDENTIFIER, result, start_line, start_col)

    def tokenize(self):
        """Proses tokenisasi utama. Return list of tokens."""
        tokens = []

        while self.current_char is not None:
            start_line = self.line
            start_col = self.column

            # Skip whitespace (spasi, tab)
            if self.current_char in ' \t\r':
                self.skip_whitespace()
                continue

            # Skip comments
            if self.current_char == '/' and self.peek() == '/':
                self.skip_comment()
                continue

            # Newlines
            if self.current_char == '\n':
                tokens.append(Token(TokenType.NEWLINE, '\\n', self.line, self.column))
                self.advance()
                continue

            # Numbers
            if self.current_char.isdigit():
                token = self.read_number()
                tokens.append(token)
                continue

            # Strings
            if self.current_char == '"':
                token = self.read_string()
                tokens.append(token)
                continue

            # Identifiers or keywords
            if self.current_char.isalpha() or self.current_char == '_':
                token = self.read_identifier()
                tokens.append(token)
                continue

            # Multi-character operators
            if self.current_char == '=' and self.peek() == '=':
                tokens.append(Token(TokenType.EQ, '==', self.line, self.column))
                self.advance()
                self.advance()
                continue

            if self.current_char == '!' and self.peek() == '=':
                tokens.append(Token(TokenType.NEQ, '!=', self.line, self.column))
                self.advance()
                self.advance()
                continue

            if self.current_char == '>' and self.peek() == '=':
                tokens.append(Token(TokenType.GTE, '>=', self.line, self.column))
                self.advance()
                self.advance()
                continue

            if self.current_char == '<' and self.peek() == '=':
                tokens.append(Token(TokenType.LTE, '<=', self.line, self.column))
                self.advance()
                self.advance()
                continue

            if self.current_char == '&' and self.peek() == '&':
                tokens.append(Token(TokenType.AND, '&&', self.line, self.column))
                self.advance()
                self.advance()
                continue

            if self.current_char == '|' and self.peek() == '|':
                tokens.append(Token(TokenType.OR, '||', self.line, self.column))
                self.advance()
                self.advance()
                continue

            # Single-character operators and punctuation
            single_char_map = {
                '+': (TokenType.PLUS, '+'),
                '-': (TokenType.MINUS, '-'),
                '*': (TokenType.MUL, '*'),
                '/': (TokenType.DIV, '/'),
                '=': (TokenType.ASSIGN, '='),
                '>': (TokenType.GT, '>'),
                '<': (TokenType.LT, '<'),
                '{': (TokenType.LBRACE, '{'),
                '}': (TokenType.RBRACE, '}'),
                '(': (TokenType.LPAREN, '('),
                ')': (TokenType.RPAREN, ')'),
            }

            if self.current_char in single_char_map:
                ttype, tval = single_char_map[self.current_char]
                tokens.append(Token(ttype, tval, self.line, self.column))
                self.advance()
                continue

            # Karakter dak dikenal
            self.error(f"Karakter dak dikenal '{self.current_char}'")

        # Filter out NEWLINE tokens and add EOF
        tokens = [t for t in tokens if t.type != TokenType.NEWLINE]
        tokens.append(Token(TokenType.EOF, 'EOF', self.line, self.column))
        return tokens


def main():
    """Untuk testing lexer secara langsung."""
    import sys

    if len(sys.argv) > 1:
        with open(sys.argv[1], 'r', encoding='utf-8') as f:
            source = f.read()
    else:
        source = 'buat x = 10\ntulis "Halo"\n'

    print(f"Source:\n{source}\n")
    lexer = Lexer(source)
    try:
        tokens = lexer.tokenize()
        print("Tokens:")
        for tok in tokens:
            print(f"  {tok}")
        print(f"\nTotal: {len(tokens)} tokens")
    except LexerError as e:
        print(f"Error: {e}")


if __name__ == '__main__':
    main()
