// t MAPHEAD GAMEMAPS OUT_DIR
// Reads the maps, writes them to OUT_DIR (MAPHEAD.T, GAMEMAPS.T), reads them
// back: "diff 0" expected (exit code 1 otherwise). Then finds the data set in
// the folder of MAPHEAD and prints its VSWAP / VGAGRAPH / AUDIOT chunk counts.
#include "testutil.h"
using namespace WolfData;

int main (int argc, char **argv)
{
    const auto v = Args (argc, argv, 3, "t MAPHEAD GAMEMAPS OUT_DIR");
    const MapSet a = MustLoadMaps (v[0], v[1]);
    int n = 0;
    for (const Map &m : a.maps)
        n += m.present;
    printf ("maps %d tag %04x first '%s' extra %zu\n", n, a.rlewTag, a.maps[0].name.c_str (), a.extra.size ());

    const std::string head = Join (v[2], "MAPHEAD.T"), maps = Join (v[2], "GAMEMAPS.T");
    std::string err;
    MakeDirs (v[2]);
    if (!SaveMaps (head, maps, a, err))
        Die ("save: " + err);
    const MapSet b = MustLoadMaps (head, maps);
    int diff = 0;
    for (int m = 0; m < NUMMAPS; m++)
    {
        if (a.maps[m].present != b.maps[m].present)
            diff++;
        else if (a.maps[m].present)
            for (int p = 0; p < MAPPLANES; p++)
                if (a.maps[m].plane[p] != b.maps[m].plane[p] || a.maps[m].name != b.maps[m].name)
                    diff++;
    }
    printf ("diff %d size %llu -> %llu\n", diff, (unsigned long long) FileSize (v[1]),
        (unsigned long long) FileSize (maps));

    DataSet d;
    FindDataSet (DirName (v[0]), false, d);
    printf ("set %s ext %s count %d exes %zu\n", d.dir.c_str (), d.ext.c_str (), d.Count (), d.exes.size ());
    if (d.Has (7) && d.Has (6) && d.Has (0))
    {
        VswapInfo vi;
        ReadVswapInfo (d.path[7], vi);
        printf ("vswap %d %d %d vga %d audio %d\n", vi.chunks, vi.spriteStart, vi.soundStart,
            VgaChunks (d.path[6]), AudioChunks (d.path[0]));
    }
    return diff != 0;
}
