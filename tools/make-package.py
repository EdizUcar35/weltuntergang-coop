# Builds the package for a friend (Wolf3D-Coop-arkadas.zip): the launcher, the
# programs and SplitWolf's lwmp art, without game data, saves or settings.
#
#   tools/make-package.sh GAME_DIR [--out ZIP] [--list paket-icerigi.txt] [--compare OLD.zip]
#
# GAME_DIR is the installed Wolf3D-Coop folder. It is only read. The programs
# come from there and not from build/: both players of a netplay game need the
# very same exe (BuildId holds the build time), so the package must hold the
# exes that are installed.
#
#   from GAME_DIR            *.exe, SDL2*.dll, gamecontrollerdb.txt, lwmp/
#   from the repository      texts, game.ini, .bat files, licences
#   from the SDK (build-win.sh downloads it)   the SDL licences
#
# Only the files named here get in, so nothing personal can slip in with the
# folder; the finished zip is read back and checked once more.
#
#   --out      default build/Wolf3D-Coop-arkadas.zip
#   --list     compares names and sizes with a list ("size  path" lines)
#   --compare  compares the contents (SHA-1) with an older package
# Exit code 0: built, checks passed. 1: a check failed. With --compare a changed
# text file is only reported, a different exe or file list is a failure.
import argparse, hashlib, os, re, sys, zipfile

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SDK = os.environ.get('SDK') or os.path.join(os.path.expanduser('~'), '.cache', 'splitwolf-sdk')
TOP = 'Wolf3D-Coop/'
W3D, WELT = 'games/wolf3d/', 'games/weltuntergang/'

FROM_GAME = [
    'Wolf3D-Coop.exe',
    W3D + 'splitwolf-wolf3d.exe', W3D + 'splitwolf-sod.exe', W3D + 'splitwolf-sodmp.exe',
    W3D + 'wolfmod.exe', W3D + 'splitwolf-editor.exe', WELT + 'splitwolf-welt.exe',
] + [g + f for g in (W3D, WELT) for f in ('SDL2.dll', 'SDL2_mixer.dll', 'gamecontrollerdb.txt')]

FROM_REPO = {
    'OKU-BENI.txt': 'tools/launcher/OKU-BENI.txt',
    'HARITA-REHBERI.txt': 'tools/launcher/HARITA-REHBERI.txt',
    'ARKADAS-ICIN.txt': 'tools/play/ARKADAS-ICIN.txt',
    'mods/OKU-BENI.txt': 'tools/launcher/mods/OKU-BENI.txt',
    W3D + 'game.ini': 'tools/launcher/games/wolf3d/game.ini',
    W3D + 'Yedek-Online-Host.bat': 'tools/vanilla/play/5-Online-Host.bat',
    W3D + 'Yedek-Online-Join.bat': 'tools/vanilla/play/6-Online-Join.bat',
    WELT + 'game.ini': 'tools/play/weltuntergang/game.ini',
    WELT + 'Yedek-Online-Host.bat': 'tools/play/Online-Host.bat',
    WELT + 'Yedek-Online-Join.bat': 'tools/play/Online-Join.bat',
}
FROM_SDK = {}
for g in (W3D, WELT):
    for f in ('README.txt', 'license-id.txt', 'license-mame.txt'):
        FROM_REPO[g + 'lisanslar/' + f] = 'splitwolf/' + f
    FROM_SDK[g + 'lisanslar/SDL2-LICENSE.txt'] = 'SDL2-2.30.11/LICENSE.txt'
    FROM_SDK[g + 'lisanslar/SDL2_mixer-LICENSE.txt'] = 'SDL2_mixer-2.8.1/LICENSE.txt'

# lwmp: manifest.txt, pics/, sounds/, sprites/ - nothing else is taken from it
LWMP_FILE = re.compile(r'^(manifest\.txt|(pics|sounds|sprites)/.+\.(bmp|wav|ogg|txt))$', re.I)
# must never be in the package, whatever the lists above say
FORBIDDEN = re.compile(
    r'\.(wl[136]|sod|sd[123m]|pdb|sav|dmp|zip|lnk|log|yedek)$'
    r'|(^|/)(config[^/]*|savegam[^/]*|netgame[^/]*|net-[^/]*|last-error\.txt|launcher\.ini|mod\.ini'
    r'|klasor-duzenle[^/]*|(audiohed|audiot|gamemaps|maphead|maptemp|vgadict|vgagraph|vgahead|vswap)\.[^/]*)$', re.I)


def die(msg):
    sys.exit('error: ' + msg)


def sha1(data):
    return hashlib.sha1(data).hexdigest()


def is_text(name):
    return name.lower().endswith(('.txt', '.ini', '.bat')) and '/lwmp/' not in name


def lwmp_files(folder):
    for d, dirs, files in os.walk(folder):
        dirs.sort()
        for f in sorted(files):
            p = os.path.join(d, f)
            rel = os.path.relpath(p, folder).replace(os.sep, '/')
            if not LWMP_FILE.match(rel):
                die('unexpected file in lwmp: ' + p)
            yield rel, p


def collect(game):
    files = {n: os.path.join(game, n) for n in FROM_GAME}
    files.update((n, os.path.join(REPO, p)) for n, p in FROM_REPO.items())
    files.update((n, os.path.join(SDK, p)) for n, p in FROM_SDK.items())
    missing = [p for p in files.values() if not os.path.isfile(p)]
    if missing:
        die('missing files:\n  ' + '\n  '.join(missing))
    # both games get the same lwmp
    for rel, p in lwmp_files(os.path.join(game, W3D, 'lwmp')):
        for g in (W3D, WELT):
            files[g + 'lwmp/' + rel] = p
    if len(files) == len(FROM_GAME) + len(FROM_REPO) + len(FROM_SDK):
        die('no lwmp files in ' + game)
    return files


def read_file(name, path):
    with open(path, 'rb') as f:
        data = f.read()
    # Notepad and cmd want CRLF, also when git checked the repository out with LF
    if is_text(name) and name in FROM_REPO:
        data = data.replace(b'\r\n', b'\n').replace(b'\n', b'\r\n')
    return data


def check_list(path, sizes):
    want, lwmp = {}, {}
    with open(path, encoding='utf-8-sig') as f:
        for line in f:
            m = re.match(r'\s*(\d+)\s+(%s\S.*?)\s*$' % TOP, line)
            if m:
                want[m.group(2)] = int(m.group(1))
            m = re.match(r'(%s\S*/lwmp)[\\/]\s+\((\d+) ' % TOP, line)
            if m:
                lwmp[m.group(1) + '/'] = int(m.group(2))
    if not want:
        die('no "size  path" lines in ' + path)
    ok = True
    have = {n: s for n, s in sizes.items() if '/lwmp/' not in n}
    for n in sorted(set(want) | set(have)):
        if n not in have or n not in want:
            print('  list: %s %s' % ('MISSING' if n not in have else 'EXTRA', n))
            ok = False
        elif want[n] != have[n]:
            print('  list: size of %s: %d, in the list %d' % (n, have[n], want[n]))
            ok = ok and is_text(n)
    for prefix, count in lwmp.items():
        n = sum(1 for x in sizes if x.startswith(prefix))
        if n != count:
            print('  list: %s has %d files, in the list %d' % (prefix, n, count))
            ok = False
    print('list: %d files + lwmp %s: %s' % (len(have), '/'.join(map(str, lwmp.values())), 'OK' if ok else 'DIFFERENT'))
    return ok


def check_old(path, hashes):
    with zipfile.ZipFile(path) as z:
        old = {i.filename: sha1(z.read(i)) for i in z.infolist() if not i.is_dir()}
    ok = True
    for n in sorted(set(old) | set(hashes)):
        if n not in old or n not in hashes:
            print('  compare: only in the %s package: %s' % ('old' if n in old else 'new', n))
            ok = False
        elif old[n] != hashes[n]:
            print('  compare: changed: ' + n)
            ok = ok and is_text(n)
    for n in sorted(hashes):
        if n.endswith('.exe'):
            print('  %s  %-22s %s' % (hashes[n][:12], n.rsplit('/', 1)[1], 'same' if old.get(n) == hashes[n] else 'DIFFERENT'))
    same = sum(old.get(n) == h for n, h in hashes.items())
    print('compare: %d of %d files the same as %s: %s' % (same, len(hashes), os.path.basename(path), 'OK' if ok else 'DIFFERENT'))
    return ok


def main():
    ap = argparse.ArgumentParser(description='Builds the package for a friend (see the comment in tools/make-package.py).')
    ap.add_argument('game')
    ap.add_argument('--out', default=os.path.join(REPO, 'build', 'Wolf3D-Coop-arkadas.zip'))
    ap.add_argument('--list')
    ap.add_argument('--compare')
    a = ap.parse_args()
    game, out = os.path.realpath(a.game), os.path.realpath(a.out)
    if not os.path.isdir(game):
        die('no folder ' + a.game)
    if os.path.normcase(out).startswith(os.path.normcase(game + os.sep)):
        die('--out may not be in the game folder')
    if a.compare and os.path.normcase(os.path.realpath(a.compare)) == os.path.normcase(out):
        die('--out and --compare are the same file')

    files = collect(game)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as z:
        for name in sorted(files):
            z.writestr(zipfile.ZipInfo.from_file(files[name], TOP + name), read_file(name, files[name]),
                       zipfile.ZIP_DEFLATED)

    # read the finished zip back
    ok = True
    sizes, hashes = {}, {}
    with zipfile.ZipFile(out) as z:
        for i in z.infolist():
            sizes[i.filename], hashes[i.filename] = i.file_size, sha1(z.read(i))
    if set(sizes) != {TOP + n for n in files}:
        print('the zip does not hold the expected files')
        ok = False
    bad = [n for n in sizes if FORBIDDEN.search(n)]
    for n in bad:
        print('  FORBIDDEN: ' + n)
    ok = ok and not bad
    print('game data, saves, settings: %s' % ('FOUND' if bad else 'none'))
    for n in FROM_GAME:
        with open(os.path.join(game, n), 'rb') as f:
            if sha1(f.read()) != hashes[TOP + n]:
                print('  differs from the game folder: ' + n)
                ok = False
    if a.list:
        ok = check_list(a.list, sizes) and ok
    if a.compare:
        ok = check_old(a.compare, hashes) and ok
    print('%s %s (%d files, %.1f MB)' % ('built' if ok else 'BUILT, BUT A CHECK FAILED:', out, len(sizes),
                                         os.path.getsize(out) / 1e6))
    sys.exit(0 if ok else 1)


main()
