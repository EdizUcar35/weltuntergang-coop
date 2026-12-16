# Dump every statetype (s_*) from Kuki's WOLF3D.EXE using its Turbo Debugger info.
import sys, struct, json
sys.path.insert(0, '.')
from tdinfo import TDInfo
td = TDInfo(sys.argv[1])
DG = 14766
img = td.load_image
syms = [(td.N(x[0]), x) for x in td.symbols]
funcs = {(x[3], x[2]): n.lstrip('_') for n, x in syms if x[3] != DG}
states = {x[2]: n.lstrip('_') for n, x in syms if n.startswith('_s_') and x[3] == DG}
out = {}
for off, name in sorted(states.items()):
    r, shp, tic, to, ts, ao, as_, nxt = struct.unpack_from('<hhhHHHHH', img, DG * 16 + off)
    f = lambda o, s: None if (o, s) == (0, 0) else funcs.get((s, o), '?%04x:%04x' % (s, o))
    out[name] = dict(rotate=r, shape=shp, tics=tic, think=f(to, ts), action=f(ao, as_),
                     next=None if nxt == 0 else states.get(nxt, '?%04x' % nxt))
json.dump(out, open(sys.argv[2], 'w'), indent=1)
print(len(out), 'states')
