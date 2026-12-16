// welt_states.inc - generated from Kuki's WOLF3D.EXE state tables
// (tools/kuki_states.py). Included at the end of wl_act2.cpp.
// Only the fields where Kuki differs from SplitWolf are changed;
// SplitWolf's Enemy::die think on death frames is kept.

statetype s_mutgiveup = {false,SPR_WELT_SANDBAGS,0,NULL,NULL,&s_mutgiveup};  // sandbags only

void WeltPatchStates (void)
{
    s_mutstand.rotate = false;
    s_mutstand.tictime = 21;
    s_mutstand.think = NULL;
    s_mutstand.next = &s_mutshoot3;
    s_mutshoot1.action = NULL;
    s_mutshoot2.action = (statefunc) T_Shoot;
    s_mutshoot2.next = &s_mutchase1;
    s_mutshoot3.tictime = 12;
    s_mutshoot3.next = &s_mutstand;
    s_mutshoot4.next = &s_mutgiveup;
    s_mutchase1.think = NULL;
    s_mutdie3.next = &s_mutdie5;
    s_mutdie4.next = &s_mutshoot4;
    s_giftdie6.action = NULL;
    s_fatdie6.action = NULL;
    s_fakeshoot2.shapenum = 321;
    s_fakeshoot2.action = NULL;
    s_fakeshoot3.shapenum = 322;
    s_fakeshoot3.action = NULL;
    s_fakeshoot4.shapenum = 323;
    s_fakeshoot4.action = NULL;
    s_fakeshoot5.shapenum = 324;
    s_fakeshoot5.action = NULL;
    s_fakeshoot6.shapenum = 321;
    s_fakeshoot6.action = NULL;
    s_fakeshoot7.shapenum = 322;
    s_fakeshoot7.action = NULL;
    s_fakeshoot8.shapenum = 323;
    s_fakeshoot8.action = NULL;
    s_fakeshoot9.shapenum = 324;
    s_mechashoot3.action = (statefunc) T_MechaFire;
    s_mechashoot5.action = (statefunc) T_MechaFire;

    // Kuki's starthitpoints: three difficulty rows (his menu has three
    // levels), first 16 enemy types. The 4th row repeats the hardest.
    static const short kukiHP[3][16] = {
        {25, 50, 100, 1, 950, 950, 200, 700, 55, 25, 25, 25, 25, 950, 950, 950},
        {25, 50, 100, 1, 1050, 1550, 300, 800, 55, 25, 25, 25, 25, 1050, 1050, 1050},
        {25, 50, 100, 1, 1200, 2400, 400, 900, 65, 25, 25, 25, 25, 1200, 1200, 1200}
    };
    for (int d = 0; d < 4; d++)
        for (int i = 0; i < 16; i++)
            starthitpoints[d][i] = kukiHP[d < 3 ? d : 2][i];
}
