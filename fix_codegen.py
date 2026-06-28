import sys
with open("src/code_generator.py", "r", encoding="utf-8") as f:
    code = f.read()

old = "        for i, stmt in enumerate(node.statements):\n            if i > 0:\n                self.output_lines.append('')  # Blank line between top-level statements\n            self.visit(stmt)"
new = "        for i, stmt in enumerate(node.statements):\n            if i > 0:\n                # Add blank line between top-level statements\n                self.output_lines.append('')\n            self.visit(stmt)"

if old in code:
    code = code.replace(old, new)
    with open("src/code_generator.py", "w", encoding="utf-8") as f:
        f.write(code)
    print("SUCCESS")
else:
    print("FAILED - pattern not found")
    # Find visit_program
    idx = code.find("visit_program")
    if idx >= 0:
        print(repr(code[idx:idx+300]))
