"""Disassemble a function from the TDINFO-annotated EXE (16-bit real mode), with symbol names and source lines."""
import sys, struct, collections, re
import capstone
from tdinfo import TDInfo
from functions import functions

class Disasm:
    def __init__(self, exe):
        self.td = td = TDInfo(exe)
        self.fs = functions(td)
        self.img = td.load_image
        self.sym = {}
        for s in td.symbols:
            n = td.N(s[0])
            if n and s[3]:
                self.sym.setdefault((s[3], s[2]), n)
        self.funcs = {}
        for mod, m in self.fs.items():
            for f in m['funcs']:
                self.funcs[f['name']] = (mod, m['seg'], f)
        # relocation table: set of file offsets (in load image) that hold segment fixups
        d = td.exe
        nrel, hdr, _, _, _, _, _, _, relo = struct.unpack_from('<HHHHHHHHH', d, 6)
        self.relocs = set()
        for k in range(nrel):
            off, seg = struct.unpack_from('<HH', d, relo + 4*k)
            self.relocs.add(seg*16 + off)
        self.md = capstone.Cs(capstone.CS_ARCH_X86, capstone.CS_MODE_16)

    def name(self, seg, off):
        return self.sym.get((seg, off))

    def dis(self, fname, out=sys.stdout):
        mod, seg, f = self.funcs[fname]
        lines = dict((o, l) for l, o in self.fs[mod]['lines'])
        base = seg*16 + f['off']
        code = self.img[base: base + f['length']]
        for ins in self.md.disasm(code, f['off']):
            ann = ''
            if ins.mnemonic == 'lcall' and re.match(r'0x[0-9a-f]+, 0x[0-9a-f]+$', ins.op_str):
                s, o = [int(x, 16) for x in ins.op_str.split(', ')]
                ann = self.name(s, o) or ''
            elif ins.mnemonic == 'call':
                try:
                    o = int(ins.op_str, 16); ann = self.name(seg, o) or ''
                except ValueError:
                    pass
            if 'word ptr [' in ins.op_str or 'byte ptr [' in ins.op_str:

                m = re.search(r'\[(0x[0-9a-f]+)\]', ins.op_str)
                if m:
                    o = int(m.group(1), 16)
                    n = self.name(14766, o)
                    if n: ann = n
            l = lines.get(ins.address)
            print('%s%5x  %-8s %-34s %s' % (('L%-5d' % l) if l else '      ', ins.address, ins.mnemonic, ins.op_str, ann), file=out)

if __name__ == '__main__':
    D = Disasm(sys.argv[1])
    D.dis(sys.argv[2])
