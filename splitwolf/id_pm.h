#ifndef __ID_PM__
#define __ID_PM__

#ifdef USE_HIRES
#define PMPageSize 16384
#else
#define PMPageSize 4096
#endif

extern int ChunksInFile;
extern int PMSpriteStart;
extern int PMSoundStart;
extern int PMSpriteTotal;

extern bool PMSoundInfoPagePadded;

// ChunksInFile+1 pointers to page starts.
// The last pointer points one byte after the last page.
extern uint8_t **PMPages;

void PM_Startup();
void PM_Shutdown();

static inline uint32_t PM_GetPageSize(int page)
{
    if(page < 0 || page >= ChunksInFile)
        Quit("PM_GetPageSize: Tried to access illegal page: %i", page);
    return (uint32_t) (PMPages[page + 1] - PMPages[page]);
}

static inline uint8_t *PM_GetPage(int page)
{
    if(page < 0 || page >= ChunksInFile)
        Quit("PM_GetPage: Tried to access illegal page: %i", page);
    return PMPages[page];
}

static inline uint8_t *PM_GetEnd()
{
    return PMPages[ChunksInFile];
}

static inline byte *PM_GetTexture(int wallpic)
{
    return PM_GetPage(wallpic);
}

#ifdef WELT
extern int PM_WeltSpriteFirst;      // = SPR_WELT_FIRST, set in wl_act1.cpp
#define WELT_VSWAP_FIRST_NEW_SPRITE 436
#define WELT_NUM_NEW_SPRITES 16
#endif

static inline uint16_t *PM_GetSprite(int shapenum)
{
#ifdef WELT
    if (shapenum >= PM_WeltSpriteFirst && shapenum < PM_WeltSpriteFirst + WELT_NUM_NEW_SPRITES)
        shapenum = WELT_VSWAP_FIRST_NEW_SPRITE + (shapenum - PM_WeltSpriteFirst);
#endif
    if (shapenum >= PMSpriteTotal)
    {
        shapenum = 0;
    }
    // correct alignment is enforced by PM_Startup()
    return (uint16_t *) (void *) PM_GetPage(PMSpriteStart + shapenum);
}

static inline byte *PM_GetSound(int soundpagenum)
{
    return PM_GetPage(PMSoundStart + soundpagenum);
}

#endif
