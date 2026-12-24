// s VSWAP_BASE VSWAP_MOD
// Compares the sprites of two VSWAPs: the same at the same place, shifted,
// and how many wall pages are the same. Tells whether a mod changed the
// order of the sprites.
#include "testutil.h"
#include <algorithm>
#include <map>
using namespace WolfData;

int main (int argc, char **argv)
{
    const auto v = Args (argc, argv, 2, "s VSWAP_BASE VSWAP_MOD");
    const Vswap base = MustLoadVswap (v[0]), mod = MustLoadVswap (v[1]);
    int same = 0;
    for (int i = 0; i < std::min (base.Sprites (), mod.Sprites ()); i++)
        same += base.pages[base.spriteStart + i] == mod.pages[mod.spriteStart + i];
    std::map<std::vector<uint8_t>, int> where;
    for (int i = 0; i < base.Sprites (); i++)
        where.emplace (base.pages[base.spriteStart + i], i);
    int shifted = 0;
    for (int i = 0; i < mod.Sprites (); i++)
    {
        const auto it = where.find (mod.pages[mod.spriteStart + i]);
        if (it != where.end () && it->second != i && shifted++ == 0)
            printf ("first shifted: base %d -> mod %d\n", it->second, i);
    }
    printf ("same %d shifted %d of %d\n", same, shifted, mod.Sprites ());
    int walls = 0;
    for (int i = 0; i < std::min (base.spriteStart, mod.spriteStart); i++)
        walls += base.pages[i] == mod.pages[i];
    printf ("walls same %d\n", walls);
    return 0;
}
