// chk MAPHEAD GAMEMAPS w|s
// Runs the map editor's co-op check on every map (w = Wolfenstein 3D tables,
// s = Spear of Destiny). Details for the first three maps and for maps with
// errors; for the first map also where players 2-4 appear.
#include "testutil.h"
#include "mapcheck.h"
using namespace WolfData;

int main (int argc, char **argv)
{
    const auto v = Args (argc, argv, 3, "chk MAPHEAD GAMEMAPS w|s");
    const MapSet s = MustLoadMaps (v[0], v[1]);
    const bool spear = v[2] == "s";
    const MapInfo::Game &g = MapInfo::GetGame (spear);
    int checked = 0, bad = 0;
    for (int m = 0; m < (spear ? 21 : 60); m++)
    {
        if (!s.maps[m].present)
            continue;
        const auto issues = MapCheck::Check (s.maps[m], g, false);
        int warnings = 0, errors = 0;
        for (const auto &i : issues)
        {
            errors += i.level == 2;
            warnings += i.level == 1;
        }
        checked++;
        bad += errors != 0;
        if (m < 3 || errors)
        {
            printf ("== map %d %s: %d err %d warn\n", m, s.maps[m].name.c_str (), errors, warnings);
            for (const auto &i : issues)
                printf ("  [%d] (%d,%d) %s\n", i.level, i.x, i.y, i.text.c_str ());
        }
        if (m == 0)
            for (const auto &q : MapCheck::Spawns (s.maps[m], g, 4))
                printf ("  spawn %d,%d same %d\n", q.x, q.y, q.sameRoom);
    }
    printf ("checked %d maps, %d with errors\n", checked, bad);
    return 0;
}
