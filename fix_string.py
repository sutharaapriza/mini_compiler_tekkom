import sys
with open('src/code_generator.py', 'r', encoding='utf-8') as f:
    content = f.read()

old = '        elif node_type == NodeType.STRING_LITERAL:\n            return repr(node.value)'
new = '        elif node_type == NodeType.STRING_LITERAL:\n            return f"\\"{node.value}\\""'

if old in content:
    content = content.replace(old, new)
    with open('src/code_generator.py', 'w', encoding='utf-8') as f:
        f.write(content)
    print('SUCCESS: String literal generation updated.')
else:
    print('FAILED: Could not find the target code.')
    idx = content.find('STRING_LITERAL')
    if idx >= 0:
        print('Context:', repr(content[idx:idx+100]))
