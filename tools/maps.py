"""Read Wolf3D GAMEMAPS/MAPHEAD (Carmack + RLEW)."""
import struct, sys

def carmack(data):
    outlen = struct.unpack_from('<H', data, 0)[0] // 2
    i = 2; out = []
    while len(out) < outlen:
        w = struct.unpack_from('<H', data, i)[0]; i += 2
        hi = w >> 8; cnt = w & 0xff
        if hi in (0xA7, 0xA8):
            if cnt == 0:
                out.append((w & 0xff00) | data[i]); i += 1
            elif hi == 0xA7:
                d = data[i]; i += 1
                s = len(out) - d
                for k in range(cnt): out.append(out[s+k])
            else:
                o = struct.unpack_from('<H', data, i)[0]; i += 2
                for k in range(cnt): out.append(out[o+k])
        else:
            out.append(w)
    return out

def rlew(words, tag):
    outlen = words[0] // 2
    out = []; i = 1
    while len(out) < outlen:
        w = words[i]; i += 1
        if w == tag:
            cnt, val = words[i], words[i+1]; i += 2
            out += [val]*cnt
        else:
            out.append(w)
    return out

def load(maphead, gamemaps):
    mh = open(maphead, 'rb').read(); gm = open(gamemaps, 'rb').read()
    tag = struct.unpack_from('<H', mh, 0)[0]
    offs = struct.unpack_from('<100I', mh, 2) if len(mh) >= 402 else struct.unpack_from('<%dI' % ((len(mh)-2)//4), mh, 2)
    maps = []
    for idx, o in enumerate(offs):
        if o in (0, 0xFFFFFFFF) or o >= len(gm):
            maps.append(None); continue
        ps = struct.unpack_from('<3I', gm, o); pl = struct.unpack_from('<3H', gm, o+12)
        w, h = struct.unpack_from('<2H', gm, o+18)
        name = gm[o+22:o+38].split(b'\0')[0].decode('latin1')
        planes = []
        for p in range(2):
            raw = gm[ps[p]:ps[p]+pl[p]]
            planes.append(rlew(carmack(raw), tag))
        maps.append(dict(idx=idx, name=name, w=w, h=h, walls=planes[0], objs=planes[1]))
    return maps

if __name__ == '__main__':
    ms = load(sys.argv[1], sys.argv[2])
    for m in ms:
        if m: print(m['idx'], m['name'], m['w'], m['h'])
