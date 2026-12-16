"""Decode Wolf3D VGAGRAPH chunks (Huffman) - pictable etc."""
import struct, sys
class VGA:
    def __init__(self, d, ext='WL6'):
        self.dict = struct.unpack('<510H', open(f'{d}/VGADICT.{ext}','rb').read()[:1020])
        h = open(f'{d}/VGAHEAD.{ext}','rb').read()
        self.offs = [h[i] | h[i+1]<<8 | h[i+2]<<16 for i in range(0, len(h)-2, 3)]
        self.g = open(f'{d}/VGAGRAPH.{ext}','rb').read()
    def raw(self, n):
        o = self.offs[n]
        nxt = next((x for x in self.offs[n+1:] if x != 0xFFFFFF), len(self.g))
        return self.g[o:nxt]
    def expand(self, n):
        src = self.raw(n)
        outlen = struct.unpack_from('<I', src, 0)[0]
        out = bytearray(); node = 254; i = 4; bit = 0
        while len(out) < outlen and i < len(src):
            b = (src[i] >> bit) & 1
            bit += 1
            if bit == 8: bit = 0; i += 1
            v = self.dict[node*2 + b]
            if v < 256:
                out.append(v); node = 254
            else:
                node = v - 256
        return bytes(out)
    def pictable(self):
        t = self.expand(0)
        return [struct.unpack_from('<hh', t, 4*k) for k in range(len(t)//4)]
if __name__ == '__main__':
    v = VGA(sys.argv[1]); pt = v.pictable()
    for k, wh in enumerate(pt): print(k, wh)
