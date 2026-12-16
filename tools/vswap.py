"""Decode Wolf3D VSWAP sprites and render a labelled contact sheet."""
import struct, re, sys
from PIL import Image, ImageDraw

def palette(path):
    vals = [int(v) for v in re.findall(r'RGB\(\s*(\d+),\s*(\d+),\s*(\d+)\)', open(path).read()) for v in v]
    return [min(255, v*4 + v//16) for v in vals]

class VSwap:
    def __init__(self, path):
        d = open(path, 'rb').read()
        self.d = d
        self.chunks, self.spritestart, self.soundstart = struct.unpack_from('<3H', d, 0)
        self.offs = struct.unpack_from('<%dI' % self.chunks, d, 6)
        self.lens = struct.unpack_from('<%dH' % self.chunks, d, 6 + 4*self.chunks)
    def chunk(self, i):
        return self.d[self.offs[i]: self.offs[i] + self.lens[i]]
    def sprite(self, n):
        c = self.chunk(self.spritestart + n)
        px = [[None]*64 for _ in range(64)]
        if len(c) < 4: return px
        left, right = struct.unpack_from('<HH', c, 0)
        for x in range(left, right + 1):
            ofs = struct.unpack_from('<H', c, 4 + 2*(x-left))[0]
            while ofs + 6 <= len(c):
                end = struct.unpack_from('<H', c, ofs)[0]
                if end == 0: break
                corr = struct.unpack_from('<h', c, ofs+2)[0]
                start = struct.unpack_from('<H', c, ofs+4)[0]
                for y in range(start//2, end//2):
                    if 0 <= corr + y < len(c): px[y][x] = c[corr + y]
                ofs += 6
        return px

def sheet(vs, pal, first, last, cols=16, scale=2, out='sheet.png'):
    n = last - first + 1; rows = (n + cols - 1)//cols
    cw = 64*scale; ch = 64*scale + 12
    im = Image.new('RGB', (cols*cw, rows*ch), (40, 40, 48))
    dr = ImageDraw.Draw(im)
    for k in range(n):
        s = vs.sprite(first + k)
        tile = Image.new('RGB', (64, 64), (152, 0, 136))
        tp = tile.load()
        for y in range(64):
            for x in range(64):
                v = s[y][x]
                if v is not None: tp[x, y] = tuple(pal[v*3:v*3+3])
        tile = tile.resize((64*scale, 64*scale), Image.NEAREST)
        cx, cy = (k % cols)*cw, (k//cols)*ch
        im.paste(tile, (cx, cy + 12))
        dr.text((cx + 2, cy), str(first + k), fill=(255, 255, 0))
    im.save(out)

if __name__ == '__main__':
    vs = VSwap(sys.argv[1]); pal = palette(sys.argv[2])
    sheet(vs, pal, int(sys.argv[3]), int(sys.argv[4]), out=sys.argv[5])
