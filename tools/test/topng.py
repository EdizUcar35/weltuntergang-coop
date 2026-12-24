# Converts the pictures of the test tools to PNG without any package:
# binary PPM (dump, v3) and uncompressed BMP (WELT_SHOT).
#
#   python3 tools/test/topng.py IN.ppm|IN.bmp OUT.png
import struct, sys, zlib


def read_ppm(d):
    parts, pos = [], 0
    while len(parts) < 4:                       # P6 width height 255
        end = pos
        while d[end:end + 1] not in (b' ', b'\n', b'\r', b'\t'):
            end += 1
        parts.append(d[pos:end])
        pos = end + 1
    w, h = int(parts[1]), int(parts[2])
    return w, h, [d[pos + y * w * 3:pos + (y + 1) * w * 3] for y in range(h)]


def read_bmp(d):
    start, = struct.unpack_from('<I', d, 10)
    head, w, h, _, bits, comp = struct.unpack_from('<IiiHHI', d, 14)
    if bits not in (8, 24, 32) or comp not in (0, 3):
        sys.exit('unsupported BMP (%d bits, compression %d)' % (bits, comp))
    step = (w * bits // 8 + 3) & ~3
    pal = d[14 + head:start]
    rows = []
    for y in range(abs(h)):
        r = d[start + y * step:start + (y + 1) * step]
        out = bytearray(w * 3)
        n = bits // 8
        if n == 1:
            for c in range(3):
                out[c::3] = r[:w].translate(bytes(pal[i * 4 + 2 - c] if i * 4 + 2 < len(pal) else 0 for i in range(256)))
        else:                                   # BGR or BGRX
            for c in range(3):
                out[c::3] = r[2 - c:w * n:n]
        rows.append(bytes(out))
    return w, abs(h), rows if h < 0 else rows[::-1]


def chunk(name, data):
    return struct.pack('>I', len(data)) + name + data + struct.pack('>I', zlib.crc32(name + data))


if len(sys.argv) != 3:
    sys.exit('usage: topng.py IN.ppm|IN.bmp OUT.png')
data = open(sys.argv[1], 'rb').read()
w, h, rows = read_ppm(data) if data[:2] == b'P6' else read_bmp(data)
with open(sys.argv[2], 'wb') as f:
    f.write(b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 2, 0, 0, 0))
            + chunk(b'IDAT', zlib.compress(b''.join(b'\0' + r for r in rows), 9)) + chunk(b'IEND', b''))
