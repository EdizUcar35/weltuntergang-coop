// cnt MAPHEAD GAMEMAPS
// Enemies per map (Wolfenstein 3D codes): lists the maps that would pass 200
// actors with 4 players on the balanced profile, and the worst one. This is
// where MAXACTORS = 1000 comes from (WL6: map 37, about 710).
#include "testutil.h"
using namespace WolfData;

// guard, officer, SS, dog, mutant: three difficulty tiers each, 4 directions
static const int standing[] = { 108, 144, 180, 116, 152, 188, 126, 162, 198, 134, 170, 206, 216, 234, 252 };
static const int patrol[] = { 112, 148, 184, 120, 156, 192, 130, 166, 202, 138, 174, 210, 220, 238, 256 };

template <size_t N> static bool In (const int (&first)[N], int code)
{
    for (int f : first)
        if (code >= f && code <= f + 3)
            return true;
    return false;
}

int main (int argc, char **argv)
{
    const auto v = Args (argc, argv, 2, "cnt MAPHEAD GAMEMAPS");
    const MapSet s = MustLoadMaps (v[0], v[1]);
    int worst = 0, worstMap = 0;
    for (int m = 0; m < NUMMAPS; m++)
    {
        if (!s.maps[m].present)
            continue;
        int st = 0, pa = 0, other = 0;
        for (int code : s.maps[m].plane[1])
        {
            if (In (standing, code))
                st++;
            else if (In (patrol, code))
                pa++;
            else if (code >= 106 && code <= 259 && code != 124)
                other++;
        }
        const int est4 = st + pa + other + (int) (st * 3.9);
        if (est4 > worst)
        {
            worst = est4;
            worstMap = m;
        }
        if (est4 > 200)
            printf ("map %2d %-16s standing %3d patrol %3d other %2d -> 4p balanced ~%d actors\n", m,
                s.maps[m].name.c_str (), st, pa, other, est4);
    }
    printf ("worst map %d ~%d\n", worstMap, worst);
    return 0;
}
