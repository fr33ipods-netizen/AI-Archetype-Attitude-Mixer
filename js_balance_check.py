"""Balance-check the inline <script> in the HTML file for unmatched braces/strings/templates.

Auto-discovers the HTML file in the same directory matching 'unified_robotic_decision*.html'
so the script keeps working as the user renames revisions (Rev00 → Rev01 → ...)."""
import glob
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
matches = sorted(glob.glob(os.path.join(HERE, 'unified_robotic_decision*.html')),
                 key=os.path.getmtime, reverse=True)
if not matches:
    print('No unified_robotic_decision*.html found in', HERE)
    raise SystemExit(1)
PATH = matches[0]
print(f'Checking: {os.path.basename(PATH)}')

with open(PATH, 'r', encoding='utf-8') as f:
    html = f.read()
m = re.search(r'<script>(.*?)</script>', html, re.DOTALL)
if not m:
    print('No inline script found')
    raise SystemExit(1)
js = m.group(1)

stack = []
i = 0
line = 1
in_str = None
in_line_comment = False
in_block_comment = False
template_depth = 0
template_expr_depth = 0
in_regex = False
in_regex_class = False
errors = []

# Tokens after which `/` starts a regex (not division). Track last meaningful token.
last_non_ws_char = ''

while i < len(js):
    c = js[i]
    nxt = js[i+1] if i+1 < len(js) else ''

    if c == '\n':
        line += 1
        if in_line_comment:
            in_line_comment = False
        i += 1
        continue

    if in_line_comment:
        i += 1
        continue

    if in_block_comment:
        if c == '*' and nxt == '/':
            in_block_comment = False
            i += 2
            continue
        i += 1
        continue

    if in_regex:
        if c == '\\':
            i += 2
            continue
        if c == '[' and not in_regex_class:
            in_regex_class = True
            i += 1
            continue
        if c == ']' and in_regex_class:
            in_regex_class = False
            i += 1
            continue
        if c == '/' and not in_regex_class:
            in_regex = False
            # Skip regex flags (g, i, m, s, u, y, d)
            j = i + 1
            while j < len(js) and js[j] in 'gimsuyd':
                j += 1
            last_non_ws_char = '/'
            i = j
            continue
        i += 1
        continue

    if in_str:
        if c == '\\':
            i += 2
            continue
        if c == in_str:
            in_str = None
            last_non_ws_char = c
        i += 1
        continue

    if template_depth > 0 and template_expr_depth == 0:
        # Inside template literal text (not expression)
        if c == '\\':
            i += 2
            continue
        if c == '$' and nxt == '{':
            template_expr_depth += 1
            stack.append(('${', line))
            i += 2
            continue
        if c == '`':
            template_depth -= 1
            last_non_ws_char = '`'
            i += 1
            continue
        i += 1
        continue

    # In normal code or in template ${...} expression
    if c == '/' and nxt == '/':
        in_line_comment = True
        i += 2
        continue
    if c == '/' and nxt == '*':
        in_block_comment = True
        i += 2
        continue
    # Regex literal: / is regex if preceded by an operator/punctuation/keyword position.
    # Simple heuristic: regex if last meaningful char is one of these (or start of input).
    if c == '/':
        regex_starters = set('([{,;:!&|?+=~^*<>%-') | {''}
        if last_non_ws_char in regex_starters or last_non_ws_char == '':
            in_regex = True
            i += 1
            continue
    if c in ('"', "'"):
        in_str = c
        i += 1
        continue
    if c == '`':
        template_depth += 1
        last_non_ws_char = '`'
        i += 1
        continue

    if c in '({[':
        stack.append((c, line))
        last_non_ws_char = c
        i += 1
        continue
    if c in ')}]':
        pair = {')': '(', '}': '{', ']': '['}[c]
        # Special-case: } closing a ${...} template expression
        if c == '}' and stack and stack[-1][0] == '${':
            stack.pop()
            template_expr_depth -= 1
            last_non_ws_char = '}'
            i += 1
            continue
        if not stack or stack[-1][0] != pair:
            errors.append(f'Unmatched {c} at line {line}; stack top = {stack[-1] if stack else None}')
            break
        stack.pop()
        last_non_ws_char = c
        i += 1
        continue
    if not c.isspace():
        last_non_ws_char = c
    i += 1

if stack:
    errors.append(f'Unclosed brackets/braces (last few): {stack[-5:]}')
if in_str:
    errors.append(f'Unterminated string (quote {in_str!r})')
if template_depth > 0:
    errors.append(f'Unterminated template literal ({template_depth} unclosed)')
if in_block_comment:
    errors.append('Unterminated block comment')

if errors:
    for e in errors:
        print('ERR:', e)
    raise SystemExit(1)
print(f'OK -- script section parsed cleanly ({len(js):,} bytes, {line} lines).')
