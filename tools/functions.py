"""List functions per module from TDINFO (name, code offset, byte length, first/last source line)."""
import sys, collections
from tdinfo import TDInfo

def functions(td):
    # index all symbols by (segment, offset)
    by_addr = collections.defaultdict(list)
    for i, s in enumerate(td.symbols):
        name, typ, off, seg, bits = s
        by_addr[(seg, off)].append(td.N(name))
    out = collections.OrderedDict()
    for si, sg in enumerate(td.segments):
        mod_i, cseg, coff, clen, sc_i, sc_n, co_i, co_n = sg
        mod = td.N(td.modules[mod_i-1][0])
        lines = []
        for c in td.correlations[co_i-1:co_i-1+co_n]:
            _, file_i, li, ln = c
            lines += td.lines[li-1:li-1+ln]
        funcs = []
        for k in range(sc_i-1, sc_i-1+sc_n):
            idx, cnt, parent, fn, off, length = td.scopes[k]
            if parent != 0:
                continue
            cands = [n for n in by_addr.get((cseg, off), []) if n]
            name = cands[0] if cands else '?'
            inside = [l for l, o in lines if off <= o < off+length]
            funcs.append(dict(name=name.lstrip('_') if name.startswith('_') else name,
                              raw=name, off=off, length=length,
                              first=min(inside) if inside else None,
                              last=max(inside) if inside else None))
        out[mod] = dict(seg=cseg, coff=coff, clen=clen, funcs=funcs, lines=lines)
    return out

if __name__ == '__main__':
    td = TDInfo(sys.argv[1])
    fs = functions(td)
    for mod, m in fs.items():
        print('==', mod, 'funcs', len(m['funcs']))
        for f in m['funcs'][:400]:
            print('  %-24s off=%5d len=%5d lines %s-%s' % (f['name'], f['off'], f['length'], f['first'], f['last']))
