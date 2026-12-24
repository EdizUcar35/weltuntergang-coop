// v3 DATA_DIR EXT LEVEL OUT.ppm
// Draws the map editor's 3D preview from the player start (LEVEL from 0).
#include "testutil.h"
#include "mapcheck.h"
#include "view3d.h"
using namespace WolfGfx;

int main (int argc, char **argv)
{
    const auto v = Args (argc, argv, 4, "v3 DATA_DIR EXT LEVEL OUT.ppm");
    Data d;
    std::string err;
    if (!d.Load (v[0], v[1], err))
        Die (err);
    const WolfData::MapSet s = MustLoadMaps (WolfData::Join (v[0], "MAPHEAD." + v[1]),
        WolfData::Join (v[0], "GAMEMAPS." + v[1]));
    const int level = atoi (v[2].c_str ());
    if (level < 0 || level >= WolfData::NUMMAPS || !s.maps[level].present)
        Die ("no level " + v[2]);
    const WolfData::Map &m = s.maps[level];
    int sx, sy;
    if (MapCheck::FindStart (m, sx, sy) < 1)
        Die ("the level has no player start");
    const double halfPi = 1.57079632679489661923;
    const double dirs[] = { halfPi, 0, -halfPi, 2 * halfPi };      // codes 19-22: N E S W
    View3D::Camera cam;
    cam.x = sx + 0.5;
    cam.y = sy + 0.5;
    cam.angle = dirs[m.At (1, sx, sy) - 19];
    Pic p;
    View3D::Render (p, 320, 200, m, d, MapInfo::GetGame (d.spear), cam, View3D::CeilingColour (d.spear, level), 2);
    SavePpm (v[3], 320, 200, p.px, d.pal);
    return 0;
}
