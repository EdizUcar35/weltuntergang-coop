# Exact text replacement that keeps a file's line endings: many files in
# splitwolf/ use CRLF, so sed and plain editors that match "\n" miss them.
#
#   python3 -c "import sys; sys.path.insert(0, 'tools'); from patch_crlf import patch; \
#               patch('splitwolf/wl_def.h', 'old text', 'new text')"
#
# old must occur exactly `count` times, otherwise nothing is written.
def patch(path, old, new, count=1):
    b = open(path, 'rb').read().decode('latin1')
    crlf = '\r\n' in b
    o = old.replace('\n', '\r\n') if crlf else old
    n = new.replace('\n', '\r\n') if crlf else new
    c = b.count(o)
    if c != count:
        raise SystemExit('%s: expected %d match, found %d for:\n%s' % (path, count, c, old[:200]))
    b = b.replace(o, n)
    open(path, 'wb').write(b.encode('latin1'))
