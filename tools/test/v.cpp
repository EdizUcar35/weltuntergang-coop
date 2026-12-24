// v VSWAP
// Reads a VSWAP and builds it again: "diff 0" (all pages the same) expected,
// exit code 1 otherwise. The file itself is not byte for byte the same
// (same=0, 112 bytes shorter with WL6; see docs/yapilacaklar.md).
#include "testutil.h"
using namespace WolfData;

int main (int argc, char **argv)
{
    const auto v = Args (argc, argv, 1, "v VSWAP");
    std::vector<uint8_t> f;
    const Vswap s = MustLoadVswap (v[0], &f);
    const std::vector<uint8_t> g = SaveVswap (s);
    Vswap t;
    if (!LoadVswap (g, t) || t.pages.size () != s.pages.size ())
        Die ("the rebuilt VSWAP cannot be read");
    int diff = 0;
    for (size_t i = 0; i < s.pages.size (); i++)
        diff += s.pages[i] != t.pages[i];
    printf ("pages %zu sprites %d diff %d size %zu -> %zu same=%d\n", s.pages.size (), s.Sprites (),
        diff, f.size (), g.size (), f == g);
    return diff != 0;
}
