#!/usr/bin/env python3
"""Small stand-in for unifdef, for machines without it (Windows).

    python3 tools/unifdef.py -UNAME [-UNAME ...] -m FILE...

Only what export-vanilla.sh needs: the given names are undefined, the files
are edited in place. An #if is resolved when its value follows from those
names alone; other conditions stay exactly as they are. Exit status like
unifdef: 0 unchanged, 1 changed, 2 error.
"""
import re
import sys

DIRECTIVE = re.compile(rb'^[ \t]*#[ \t]*(ifdef|ifndef|if|elif|else|endif)\b(.*)$', re.S)
TOKEN = re.compile(r'\s*(defined\s*\(\s*\w+\s*\)|defined\s+\w+|&&|\|\||==|!=|<=|>=|[!()<>+\-*/%]|\w+)')


class Error(Exception):
    pass


def strip_comments(text, in_comment):
    """Returns (text without comments, still inside a /* comment)."""
    out, i, quote = [], 0, ''
    while i < len(text):
        two = text[i:i + 2]
        if in_comment:
            if two == '*/':
                in_comment = False
                i += 2
            else:
                i += 1
        elif quote:
            out.append(text[i])
            if text[i] == '\\':
                out.append(text[i + 1:i + 2])
                i += 1
            elif text[i] == quote:
                quote = ''
            i += 1
        elif two == '//':
            break
        elif two == '/*':
            in_comment = True
            out.append(' ')
            i += 2
        else:
            if text[i] in '"\'':
                quote = text[i]
            out.append(text[i])
            i += 1
    return ''.join(out), in_comment


def evaluate(expr, undefined):
    """True, False or None (depends on other names)."""
    if not any(re.search(r'\b%s\b' % re.escape(n), expr) for n in undefined):
        return None
    tokens, pos = [], 0
    expr = expr.strip()
    while pos < len(expr):
        m = TOKEN.match(expr, pos)
        if not m:
            raise Error('cannot parse "%s"' % expr)
        tokens.append(m.group(1))
        pos = m.end()

    def peek():
        return tokens[0] if tokens else None

    def primary():
        if not tokens:
            raise Error('cannot parse "%s"' % expr)
        t = tokens.pop(0)
        if t == '!':
            v = primary()
            return None if v is None else not v
        if t == '(':
            v = either()
            if peek() != ')':
                raise Error('cannot parse "%s"' % expr)
            tokens.pop(0)
            return v
        m = re.match(r'defined\W+(\w+)', t)
        if m:
            return False if m.group(1) in undefined else None
        if not re.match(r'\w+$', t):
            raise Error('cannot parse "%s"' % expr)
        if re.match(r'\d', t):
            return int(t.rstrip('uUlL'), 0) != 0
        return False if t in undefined else None

    def both():
        v = primary()
        while peek() == '&&':
            tokens.pop(0)
            w = primary()
            v = False if v is False or w is False else (None if None in (v, w) else True)
        return v

    def either():
        v = both()
        while peek() == '||':
            tokens.pop(0)
            w = both()
            v = True if v is True or w is True else (None if None in (v, w) else False)
        return v

    v = either()
    if tokens:      # comparisons and arithmetic with one of our names
        raise Error('cannot evaluate "%s"' % expr)
    return v


def process(data, undefined):
    out = []
    # One entry per open #if: [outer text kept, state, a branch line was written]
    # state: 'pass' unknown branch, 'on' true branch, 'off' false so far,
    #        'done' the true branch is over
    stack = []
    keep = True
    in_comment = False
    lines = data.splitlines(keepends=True) if b'\r' not in data else re.findall(rb'[^\n]*\n|[^\n]+', data)
    i = 0
    while i < len(lines):
        start = i
        line = lines[i]
        i += 1
        m = None if in_comment else DIRECTIVE.match(line)
        if m:
            while line.rstrip(b'\r\n').endswith(b'\\') and i < len(lines):
                line = line.rstrip(b'\r\n')[:-1] + b' ' + lines[i]
                i += 1
            m = DIRECTIVE.match(line)
        raw = b''.join(lines[start:i])
        text, in_comment = strip_comments(line.decode('latin-1'), in_comment)
        if not m:
            if keep:
                out.append(raw)
            continue

        word = m.group(1).decode()
        rest = re.sub(r'^\s*#\s*\w+', '', text).strip()
        if word in ('ifdef', 'ifndef', 'if'):
            if not keep:
                stack.append([False, 'done', False])
                continue
            if word == 'if':
                v = evaluate(rest, undefined)
            else:
                name = rest.split()[0]
                v = (word == 'ifndef') if name in undefined else None
            state = {None: 'pass', True: 'on', False: 'off'}[v]
            stack.append([True, state, v is None])
            if v is None:
                out.append(raw)
            keep = v is not False
            continue

        if not stack:
            raise Error('line %d: #%s without #if' % (start + 1, word))
        top = stack[-1]
        outer, state, written = top
        if word == 'endif':
            stack.pop()
            keep = outer
            if outer and written:
                out.append(raw)
        elif not outer:
            pass
        elif word == 'else':
            if state == 'pass':
                out.append(raw)
                keep = True
            elif state == 'off':
                if written:
                    out.append(raw)
                keep = True
            else:
                keep = False
            top[1] = 'done' if state == 'on' else state
        else:   # elif
            if state in ('on', 'done'):
                top[1] = 'done'
                keep = False
                continue
            v = evaluate(rest, undefined)
            if v is False:
                keep = False
                # a dropped #elif: what was written before it stays open
                top[1] = 'off'
            elif v is None:
                if written:
                    out.append(raw)
                else:   # first branch that stays: #elif becomes #if (same width)
                    out.append(re.sub(rb'(#[ \t]*)elif', rb'\1if  ', raw, count=1))
                    top[2] = True
                top[1] = 'pass'
                keep = True
            else:
                if written:
                    raise Error('line %d: #elif that is always true' % (start + 1))
                top[1] = 'on'
                keep = True
    if stack:
        raise Error('#if without #endif')
    return b''.join(out)


def main(argv):
    undefined = {a[2:] for a in argv if a.startswith('-U') and len(a) > 2}
    files = [a for a in argv if not a.startswith('-')]
    other = [a for a in argv if a.startswith('-') and a != '-m' and a[2:] not in undefined]
    if not undefined or not files or other or '-m' not in argv:
        print(__doc__, file=sys.stderr)
        return 2
    changed = 0
    for name in files:
        with open(name, 'rb') as f:
            old = f.read()
        try:
            new = process(old, undefined)
        except Error as e:
            print('%s: %s' % (name, e), file=sys.stderr)
            return 2
        if new != old:
            changed = 1
            with open(name, 'wb') as f:
                f.write(new)
    return changed


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
