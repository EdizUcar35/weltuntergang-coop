"""Compare per-function source line spans in the mod EXE (TDINFO) with id Software's released source."""
import re, sys, os, collections
from tdinfo import TDInfo
from functions import functions

def id_functions(path):
    src = open(path, encoding='latin1').read().split('\n')
    res = {}
    i = 0
    n = len(src)
    while i < n:
        line = src[i]
        m = re.match(r'^(?:[A-Za-z_][\w\s\*]*?\s+\**)?([A-Za-z_]\w*)\s*\(([^;]*)$', line)
        if m and not line.startswith((' ', '\t', '#', '/', '{', '}')) and m.group(1) not in ('if','while','for','switch','return'):
            name = m.group(1)
            # find opening brace within next lines (K&R param decls allowed)
            j = i
            while j < n and '{' not in src[j] and not src[j].rstrip().endswith(';'):
                j += 1
            if j < n and '{' in src[j]:
                depth = 0; k = j
                while k < n:
                    s = re.sub(r'//.*', '', src[k])
                    depth += s.count('{') - s.count('}')
                    if depth == 0 and k >= j and '}' in s:
                        break
                    k += 1
                res.setdefault(name, (i+1, k+1))
                i = k
        i += 1
    return res

def main(exe, srcdir):
    td = TDInfo(exe)
    fs = functions(td)
    report = collections.OrderedDict()
    for mod, m in fs.items():
        p = os.path.join(srcdir, mod + '.C')
        if not os.path.exists(p) or not m['funcs']:
            continue
        idf = id_functions(p)
        rows = []
        prev_shift = 0
        for f in m['funcs']:
            name = f['name']
            if f['first'] is None:
                continue
            kspan = f['last'] - f['first']
            if name in idf:
                o, c = idf[name]
                ispan = c - o
                shift = f['first'] - o
                rows.append((name, f['length'], kspan, ispan, kspan - ispan, shift, shift - prev_shift))
                prev_shift = shift + (kspan - ispan)
            else:
                rows.append((name, f['length'], kspan, None, None, None, None))
        missing = sorted(set(idf) - {f['name'] for f in m['funcs']})
        report[mod] = (rows, missing)
    return report

if __name__ == '__main__':
    rep = main(sys.argv[1], sys.argv[2])
    for mod, (rows, missing) in rep.items():
        changed = [r for r in rows if r[3] is None or r[4] != 0 or (r[6] or 0) != 0]
        print('== %s  funcs=%d  changed_or_shifted=%d' % (mod, len(rows), len(changed)))
        for r in changed:
            if r[3] is None:
                print('   NEW   %-22s bytes=%5d lines=%d' % (r[0], r[1], r[2]))
            else:
                print('   %-28s bytes=%5d span %4d vs id %4d  (in-func %+4d, before-func %+4d)' % (r[0], r[1], r[2], r[3], r[4], r[6]))
        if missing:
            print('   not in exe (unused/removed/ifdef):', ', '.join(missing))
