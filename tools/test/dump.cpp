// dump DATA_DIR EXT OUT.ppm
// Tests the map editor's graphics reader: palette, both fonts (with the
// Turkish letters), walls and sprites (WL6 numbers) in one 640x400 picture.
#include "testutil.h"
#include "wolfgfx.h"
using namespace WolfGfx;

int main (int argc, char **argv)
{
    const auto v = Args (argc, argv, 3, "dump DATA_DIR EXT OUT.ppm");
    Data d;
    std::string err;
    if (!d.Load (v[0], v[1], err))
        Die (err);
    printf ("walls %zu sprites %zu door %d font h %d %d\n", d.walls.size (), d.sprites.size (), d.doorWall,
        d.font[0].height, d.font[1].height);
    Canvas cv;
    cv.Init (640, 400);
    cv.Fill (0, 0, 640, 400, 0x2d);
    cv.Text (d.font[0], 4, 4, 0x17, "Küçük yazı: ÇĞİÖŞÜ çğıöşü Harita editörü 0123 !?");
    cv.Text (d.font[1], 4, 20, 0x13, "BÜYÜK: Haritalarım Düşman Eşya Çıkış");
    for (int i = 0; i < 40; i++)
        if (d.Wall (i * 2))
            cv.Draw (*d.Wall (i * 2), 4 + (i % 20) * 31, 44 + (i / 20) * 31, 30, 30);
    for (int i = 0; i < 60; i++)
        if (d.Sprite (i + 2))
            cv.Draw (*d.Sprite (i + 2), 4 + (i % 20) * 31, 110 + (i / 20) * 31, 30, 30);
    const int enemies[] = { 50, 238, 138, 99, 187, 95, 296, 385, 360, 396, 307, 321, 334, 288 };
    int x = 4;
    for (int e : enemies)
    {
        if (d.Sprite (e))
            cv.Draw (*d.Sprite (e), x, 210, 40, 40);
        x += 40;
    }
    SavePpm (v[2], 640, 400, cv.px, d.pal);
    return 0;
}
