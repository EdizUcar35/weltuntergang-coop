// testutil.h - shared by the small test programs in this folder: UTF-8
// arguments (Windows gives main() the ANSI code page), a usage check and
// PPM output.

#pragma once

#include "wolfdata.h"

#include <stdio.h>
#include <stdlib.h>
#include <string>
#include <vector>

#ifdef _WIN32
#define WIN32_LEAN_AND_MEAN
#define NOMINMAX
#include <windows.h>
#include <shellapi.h>
#endif

// the arguments without the program name; prints usage and exits if fewer than need
inline std::vector<std::string> Args (int argc, char **argv, int need, const char *usage)
{
    std::vector<std::string> a;
#ifdef _WIN32
    (void) argv;
    int n = 0;
    wchar_t **w = CommandLineToArgvW (GetCommandLineW (), &n);
    for (int i = 1; i < n; i++)
    {
        const int len = WideCharToMultiByte (CP_UTF8, 0, w[i], -1, nullptr, 0, nullptr, nullptr);
        std::string s (len, 0);
        WideCharToMultiByte (CP_UTF8, 0, w[i], -1, &s[0], len, nullptr, nullptr);
        s.resize (len - 1);
        a.push_back (s);
    }
    LocalFree (w);
    (void) argc;
#else
    for (int i = 1; i < argc; i++)
        a.push_back (argv[i]);
#endif
    if ((int) a.size () < need)
    {
        fprintf (stderr, "usage: %s\n", usage);
        exit (2);
    }
    return a;
}

inline void Die (const std::string &what)
{
    fprintf (stderr, "error: %s\n", what.c_str ());
    exit (1);
}

inline WolfData::MapSet MustLoadMaps (const std::string &maphead, const std::string &gamemaps)
{
    WolfData::MapSet s;
    std::string err;
    if (!WolfData::LoadMaps (maphead, gamemaps, s, err))
        Die (gamemaps + ": " + err);
    return s;
}

inline WolfData::Vswap MustLoadVswap (const std::string &path, std::vector<uint8_t> *file = nullptr)
{
    std::vector<uint8_t> f;
    WolfData::Vswap v;
    if (!WolfData::ReadFile (path, f) || !WolfData::LoadVswap (f, v))
        Die ("cannot read " + path);
    if (file)
        *file = f;
    return v;
}

// 8-bit picture + palette -> binary PPM
inline void SavePpm (const std::string &path, int w, int h, const std::vector<uint8_t> &px,
    const uint8_t pal[256][3])
{
    const std::string head = "P6 " + std::to_string (w) + " " + std::to_string (h) + " 255\n";
    std::vector<uint8_t> out (head.begin (), head.end ());
    for (int i = 0; i < w * h; i++)
        out.insert (out.end (), pal[px[i]], pal[px[i]] + 3);
    if (!WolfData::WriteFile (path, out))
        Die ("cannot write " + path);
}
