# Mini Compiler Bahasa Palembang - Main Compiler
# Mata Kuliah: Teknik Kompilasi
#
# Fungsi: Orchestrator yang menghubungkan Lexer → Parser → Semantic Analyzer → Code Generator
# Juga menangani file I/O dan eksekusi hasil generate Python.

import sys
import os
import subprocess
import tempfile
import argparse

from src.lexer import Lexer, LexerError
from src.parser import Parser, ParseError
from src.semantic_analyzer import SemanticAnalyzer, SemanticError
from src.code_generator import CodeGenerator, CodeGenerationError


class Compiler:
    """Compiler utama untuk Bahasa Palembang."""

    def __init__(self):
        self.source = ''
        self.source_path = ''
        self.tokens = []
        self.ast = None
        self.python_code = ''
        self.errors = []

    def compile(self, source_path, output_path=None, run=True, lex_only=False, parse_only=False):
        """Pipeline kompilasi lengkap.

        Args:
            source_path: Path ke file .plg
            output_path: Path untuk output .py (optional)
            run: Apakah menjalankan hasil kompilasi
            lex_only: Hanya melakukan lexical analysis
            parse_only: Hanya melakukan lexical + syntax analysis

        Returns:
            dict: Hasil kompilasi dengan 'success', 'python_code', 'output', 'error'
        """
        self.source_path = source_path
        result = {
            'success': False,
            'python_code': '',
            'output': '',
            'error': '',
            'tokens': [],
            'ast': None,
        }

        try:
            # === STAGE 1: Read Source ===
            if not os.path.exists(source_path):
                raise FileNotFoundError(f"File Sumber Dak Ditemuke: {source_path}")

            with open(source_path, 'r', encoding='utf-8') as f:
                self.source = f.read()

            if not self.source.strip():
                raise ValueError("File Sumber Kosong")

            print(f"[INFO] Lagi Maco File Sumber: {source_path}")
            print(f"[INFO] Kode Sumber ({len(self.source)} chars):")
            print('-' * 50)
            print(self.source)
            print('-' * 50)

            # === STAGE 2: Lexical Analysis ===
            print("\n[TAHAP 1] Ngurai Kato (Lexer)...")
            lexer = Lexer(self.source)
            self.tokens = lexer.tokenize()
            result['tokens'] = self.tokens

            print(f"  Jumlah Token: {len(self.tokens)}")
            for tok in self.tokens:
                print(f"    {tok}")

            if lex_only:
                result['success'] = True
                return result

            # === STAGE 3: Syntax Analysis (Parsing) ===
            print("\n[TAHAP 2] Nyusun Aturan Kato (Parser)...")
            parser = Parser(self.tokens)
            self.ast = parser.parse()
            result['ast'] = self.ast

            print("  Pohon Sintaks (AST) Berhasil Dibuat.")
            debug_print_ast(self.ast, 1)

            if parse_only:
                result['success'] = True
                return result

            # === STAGE 4: Semantic Analysis ===
            print("\n[TAHAP 3] Merikso Makno Program...")
            analyzer = SemanticAnalyzer()
            analyzer.analyze(self.ast)
            print("  Dak Ado Kasalahan Makno Program.")

            # Print symbol table
            print("  Daftar Simbol:")
            for scope_idx, scope in enumerate(analyzer.symbol_table.scopes):
                print(f"    Ruang Lingkup {scope_idx}:")
                for name, info in scope.items():
                    print(f"      {name} : {info.var_type} (di deklarasi di baris {info.declared_at[0]})")

            # === STAGE 5: Code Generation ===
            print("\n[TAHAP 4] Ngubah Kode ke Python...")
            generator = CodeGenerator()
            self.python_code = generator.generate(self.ast)
            result['python_code'] = self.python_code

            print("  Kode Python Dihasilke:")
            print('-' * 50)
            print(self.python_code)
            print('-' * 50)

            # === STAGE 6: Write Output ===
            if output_path is None:
                # Default: same name with .py extension
                base = os.path.splitext(source_path)[0]
                output_path = base + '.py'

            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(self.python_code)

            print(f"\nKode Python Disimpan di: {output_path}")

            # === STAGE 7: Execution ===
            if run:
                print(f"\n[TAHAP 5] Ngalanke Program...")
                print('=' * 50)
                exec_result = self.run_python(output_path)
                result['output'] = exec_result
                print('=' * 50)
                print(f"[INFO] Program Selesai Dijalanke.")
            else:
                print(f"\n[INFO] Dak Jadi Ngalanke Program (--no-run flag).")

            result['success'] = True
            return result

        except FileNotFoundError as e:
            result['error'] = str(e)
            print(f"\n[EROR] {e}", file=sys.stderr)
            return result
        except ValueError as e:
            result['error'] = str(e)
            print(f"\n[EROR] {e}", file=sys.stderr)
            return result
        except LexerError as e:
            result['error'] = str(e)
            print(f"\n[EROR] {e}", file=sys.stderr)
            return result
        except ParseError as e:
            result['error'] = str(e)
            print(f"\n[EROR] {e}", file=sys.stderr)
            return result
        except SemanticError as e:
            result['error'] = str(e)
            print(f"\n[EROR] {e}", file=sys.stderr)
            return result
        except CodeGenerationError as e:
            result['error'] = str(e)
            print(f"\n[EROR] {e}", file=sys.stderr)
            return result
        except Exception as e:
            result['error'] = f"Eror Dak Diduga: {str(e)}"
            print(f"\n[EROR] {result['error']}", file=sys.stderr)
            import traceback
            traceback.print_exc()
            return result

    def run_python(self, py_file):
        """Jalankan file Python hasil kompilasi dan tangkap outputnya."""
        try:
            result = subprocess.run(
    [sys.executable, os.path.abspath(py_file)],
    capture_output=True,
    text=True,
    timeout=30
)
            output = ''

            if result.stdout:
                output += result.stdout
                print(result.stdout, end='')

            if result.stderr:
                output += result.stderr
                print(result.stderr, end='', file=sys.stderr)

            return output

        except subprocess.TimeoutExpired:
            return "[EROR] Ngalanke Program Lebat (30s)"
        except Exception as e:
            return f"[EROR] Gagal Ngalanke Program: {e}"

    def compile_code(self, source_code, run=True, input_values=None):
        """Compile langsung dari string kode sumber (tanpa file).
        
        Args:
            source_code: Kode sumber Bahasa Palembang sebagai string
            run: Apakah menjalankan hasil kompilasi
            input_values: List nilai input untuk simulasi stdin (untuk testing)
        """
        self.source = source_code
        result = {
            'success': False,
            'python_code': '',
            'output': '',
            'error': '',
        }

        try:
            # Lexical Analysis
            lexer = Lexer(self.source)
            self.tokens = lexer.tokenize()

            # Syntax Analysis
            parser = Parser(self.tokens)
            self.ast = parser.parse()

            # Semantic Analysis
            analyzer = SemanticAnalyzer()
            analyzer.analyze(self.ast)

            # Code Generation
            generator = CodeGenerator()
            self.python_code = generator.generate(self.ast)
            result['python_code'] = self.python_code

            # Execution
            if run:
                exec_result = self.run_python_code(self.python_code, input_values)
                result['output'] = exec_result

            result['success'] = True
            return result

        except (LexerError, ParseError, SemanticError, CodeGenerationError) as e:
            result['error'] = str(e)
            return result
        except Exception as e:
            result['error'] = f"Eror Dak Diduga: {str(e)}"
            return result

    def run_python_code(self, python_code, input_values=None):
        """Jalankan kode Python dari string dan tangkap output."""
        import io

        old_stdin = sys.stdin
        old_stdout = sys.stdout
        old_stderr = sys.stderr

        try:
            # Redirect stdin if input_values provided
            if input_values is not None:
                sys.stdin = io.StringIO('\n'.join(str(v) for v in input_values) + '\n')

            # Capture output
            output_buffer = io.StringIO()
            sys.stdout = output_buffer
            sys.stderr = output_buffer

            # Execute
            exec_globals = {'__name__': '__main__'}
            exec(python_code, exec_globals)

            return output_buffer.getvalue()

        except Exception as e:
            return f"[EROR RUNTIME] {str(e)}"
        finally:
            sys.stdin = old_stdin
            sys.stdout = old_stdout
            sys.stderr = old_stderr


def debug_print_ast(node, indent=0):
    """Utility untuk debug: print AST tree."""
    prefix = "  " * indent

    if hasattr(node, 'statements') and hasattr(node.node_type, 'name') and \
       node.node_type.name in ('PROGRAM', 'BLOCK'):
        print(f"{prefix}{node.node_type.name} ({len(node.statements)} pernyataan):")
        for stmt in node.statements:
            debug_print_ast(stmt, indent + 1)
        return

    node_map = {
        'VAR_DECL': lambda n: f"VAR_DECL: {n.name} =",
        'ASSIGNMENT': lambda n: f"ASSIGNMENT: {n.name} =",
        'IF_STATEMENT': lambda n: f"IF:" + (" (with else)" if n.else_branch else ""),
        'WHILE_STATEMENT': lambda n: f"WHILE:",
        'PRINT_STATEMENT': lambda n: f"PRINT:",
        'INPUT_STATEMENT': lambda n: f"INPUT: {n.name}",
        'BINARY_OP': lambda n: f"BINARY_OP ({n.operator}):",
        'UNARY_OP': lambda n: f"UNARY_OP ({n.operator}):",
        'NUMBER_LITERAL': lambda n: f"NUMBER: {n.value}",
        'STRING_LITERAL': lambda n: f"STRING: '{n.value}'",
        'BOOLEAN_LITERAL': lambda n: f"BOOLEAN: {n.value}",
        'IDENTIFIER': lambda n: f"ID: {n.name}",
    }

    name = node.node_type.name if hasattr(node.node_type, 'name') else str(node.node_type)
    formatter = node_map.get(name, lambda n: str(n))
    print(f"{prefix}{formatter(node)}")

    # Handle children recursively
    if hasattr(node, 'value') and hasattr(node.value, 'node_type'):
        debug_print_ast(node.value, indent + 1)
    if hasattr(node, 'condition') and hasattr(node.condition, 'node_type'):
        debug_print_ast(node.condition, indent + 1)
    if hasattr(node, 'then_branch'):
        debug_print_ast(node.then_branch, indent + 1)
    if hasattr(node, 'else_branch') and node.else_branch:
        debug_print_ast(node.else_branch, indent + 1)
    if hasattr(node, 'body'):
        debug_print_ast(node.body, indent + 1)
    if hasattr(node, 'left') and hasattr(node.left, 'node_type'):
        debug_print_ast(node.left, indent + 1)
    if hasattr(node, 'right') and hasattr(node.right, 'node_type'):
        debug_print_ast(node.right, indent + 1)
    if hasattr(node, 'operand') and hasattr(node.operand, 'node_type'):
        debug_print_ast(node.operand, indent + 1)
    if hasattr(node, 'expression') and hasattr(node.expression, 'node_type'):
        debug_print_ast(node.expression, indent + 1)


def main():
    """CLI entry point."""
    parser = argparse.ArgumentParser(
        description='Mini Compiler Bahasa Palembang (.plg) → Python (.py)',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python src/compiler.py examples/full_demo.plg
  python src/compiler.py examples/full_demo.plg --no-run
  python src/compiler.py examples/full_demo.plg --lex-only
  python src/compiler.py examples/full_demo.plg -o output.py
        """
    )

    parser.add_argument('source', help='Path ke file sumber .plg')
    parser.add_argument('-o', '--output', help='Path untuk file output .py')
    parser.add_argument('--no-run', action='store_true', help='Jangan jalankan hasil kompilasi')
    parser.add_argument('--lex-only', action='store_true', help='Hanya lakukan lexical analysis')
    parser.add_argument('--parse-only', action='store_true', help='Hanya lakukan parsing (lex + syntax)')

    args = parser.parse_args()

    compiler = Compiler()
    result = compiler.compile(
        source_path=args.source,
        output_path=args.output,
        run=not args.no_run,
        lex_only=args.lex_only,
        parse_only=args.parse_only,
    )

    if result['success']:
        print(f"\n✅ Kompilasi Berhasil!")
        sys.exit(0)
    else:
        print(f"\n❌ Kompilasi Gagal!")
        sys.exit(1)


if __name__ == '__main__':
    main()
