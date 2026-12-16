# Parse SplitWolf state definitions: statetype NAME = {rot,shape,tics,think,action,&next};
import re, sys, json, glob
pat = re.compile(r'^\s*statetype\s+(s_\w+)\s*=\s*\{([^}]*)\}', re.M)
out = {}
for f in sorted(glob.glob(sys.argv[1] + '/*.cpp')):
    txt = open(f, encoding='latin1').read()
    for m in pat.finditer(txt):
        parts = [p.strip() for p in m.group(2).split(',')]
        if len(parts) != 6: continue
        fn = lambda s: None if s in ('NULL', '0') else re.sub(r'\(\s*statefunc\s*\)', '', s).strip()
        out.setdefault(m.group(1), []).append(dict(file=f.split('/')[-1], rotate=parts[0], shape=parts[1],
            tics=parts[2], think=fn(parts[3]), action=fn(parts[4]), next=parts[5].lstrip('&') if parts[5] not in ('NULL','0') else None))
json.dump(out, open(sys.argv[2], 'w'), indent=1)
print(len(out), sum(len(v) for v in out.values()))
