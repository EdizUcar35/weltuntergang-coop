# A tiny STUN server for local tests of the join code (RFC 5389 binding
# response with XOR-MAPPED-ADDRESS). It always answers 85.107.92.172 as the
# public address (nicer screenshots), with the caller's real port.
#
#   python3 tools/test/fake-stun.py 3478 &
#   SW_STUN=127.0.0.1:3478 build/w3d-test --host ...
import socket, struct, sys
s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
s.bind(('127.0.0.1', int(sys.argv[1])))
while True:
    d, a = s.recvfrom(1500)
    if len(d) < 20 or d[0:2] != b'\x00\x01':
        continue
    tid = d[4:20]
    port = a[1]
    ip = socket.inet_aton('85.107.92.172')
    xp = port ^ 0x2112
    xip = bytes(b ^ m for b, m in zip(ip, b'\x21\x12\xa4\x42'))
    attr = struct.pack('>HHBBH', 0x0020, 8, 0, 1, xp) + xip
    resp = struct.pack('>HH', 0x0101, len(attr)) + tid + attr
    s.sendto(resp, a)
