"""Borland Turbo Debugger (TDINFO v3.x) symbol table reader for DOS MZ executables.
Usage: python3 tdinfo.py WOLF3D.EXE
"""
import struct, sys

HDR_FMT = '<HHIHHHHHHHHHHHHIIBHHBH'
HDR_FIELDS = ['magic','version','names_pool_size','names_count','types_count','members_count',
              'symbols_count','globals_count','modules_count','locals_count','scopes_count',
              'line_numbers_count','source_files_count','segments_count','correlations_count',
              'image_size','debugger_hook','program_flags','string_segment','data_count','filler',
              'extension_size']

def dosdt(v):
    tm = v & 0xffff; dt = v >> 16
    return "%04d-%02d-%02d %02d:%02d" % (1980+(dt>>9), (dt>>5)&15, dt&31, tm>>11, (tm>>5)&63)

class TDInfo:
    def __init__(self, path):
        d = open(path, 'rb').read()
        _, lastp, pages, nrel, hdrpar = struct.unpack_from('<2sHHHH', d, 0)
        self.hdr_paras = hdrpar
        img = (pages-1)*512 + (lastp or 512)
        self.exe = d
        self.load_image = d[hdrpar*16:img]
        t = d[img:]
        self.t = t
        h = dict(zip(HDR_FIELDS, struct.unpack_from(HDR_FMT, t, 0)))
        assert h['magic'] == 0x52FB, 'no TDINFO'
        self.h = h
        pool = t[len(t)-h['names_pool_size']:]
        self.names = [b''] + pool.split(b'\0')
        o = 48 + h['extension_size']
        def table(fmt, count):
            nonlocal o
            sz = struct.calcsize(fmt)
            rows = [struct.unpack_from(fmt, t, o + i*sz) for i in range(count)]
            o += sz*count
            return rows
        self.symbols = table('<HHHHB', h['symbols_count'])
        self.modules = table('<HBBHHHHHH', h['modules_count'])
        self.srcfiles = table('<HI', h['source_files_count'])
        self.lines = table('<HH', h['line_numbers_count'])
        self.scopes = table('<HHHHHH', h['scopes_count'])
        self.segments = table('<HHHHHHHH', h['segments_count'])
        self.correlations = table('<HHHH', h['correlations_count'])
        self.types_off = o

    def N(self, i):
        return self.names[i].decode('latin1') if 0 < i < len(self.names) else ''

if __name__ == '__main__':
    td = TDInfo(sys.argv[1])
    print(td.h)
    for s in td.segments[:5]: print('seg', s, td.N(td.modules[s[0]-1][0]))
    for c in td.correlations[:5]: print('corr', c)
    print('types @', td.types_off, 'remaining', len(td.t) - td.types_off - td.h['names_pool_size'])
