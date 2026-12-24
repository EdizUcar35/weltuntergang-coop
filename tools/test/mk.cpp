// mk MAPHEAD GAMEMAPS OUT_DIR EXT SLOT,SLOT...
// Makes test maps: copies the maps of the given slots (from 0), changes the
// wall at (30,31) and the object at (31,31) and names them "Custom k". The
// output holds only those maps. Source for "wolfmod addmap" tests.
#include "testutil.h"
using namespace WolfData;

int main (int argc, char **argv)
{
    const auto v = Args (argc, argv, 5, "mk MAPHEAD GAMEMAPS OUT_DIR EXT SLOT,SLOT...");
    const MapSet s = MustLoadMaps (v[0], v[1]);
    MapSet o = s;
    for (Map &m : o.maps)
        m.present = false;
    int k = 0;
    for (const char *p = v[4].c_str (); *p; )
    {
        char *end;
        const long slot = strtol (p, &end, 10);
        if (end == p || slot < 0 || slot >= NUMMAPS || !s.maps[slot].present || k >= NUMMAPS)
            Die ("bad slot list " + v[4]);
        p = *end == ',' ? end + 1 : end;
        Map m = s.maps[slot];
        m.At (0, 30, 31) = m.At (0, 30, 31) == 2 ? 3 : 2;
        m.At (1, 31, 31) = m.At (1, 31, 31) == 25 ? 26 : 25;
        m.name = "Custom " + std::to_string (k);
        o.maps[k++] = m;
    }
    std::string err;
    MakeDirs (v[2]);
    if (!SaveMaps (Join (v[2], "MAPHEAD." + v[3]), Join (v[2], "GAMEMAPS." + v[3]), o, err))
        Die ("save: " + err);
    printf ("ok, %d maps\n", k);
    return 0;
}
