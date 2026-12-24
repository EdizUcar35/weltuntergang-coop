# Teknik notlar

Bulgular, dosya biçimleri, motorun davranışı, iç yapılar. Sayılar ölçülmüş
değerlerdir (ölçüldükleri dosya yazılı). **[emin değilim]** işaretli yerler
doğrulanmadı.

İçindekiler: 1 veri dosyaları · 2 harita kodları · 3 motor davranışı ·
4 kayıtlar · 5 internet oyunu · 6 co-op · 7 bölünmüş ekran/overlay ·
8 launcher · 9 wolfmod · 10 editör · 11 derleme zinciri · 12 test
kancaları ve test programları · 13 kullanıcının bilgisayarı ·
14 Weltuntergang · 15 geliştirme arşivi ve çökme adresi

---

## 1. Veri dosyaları

Her oyunun 8 dosyası: `AUDIOHED AUDIOT GAMEMAPS MAPHEAD VGADICT VGAGRAPH
VGAHEAD VSWAP` + uzantı. Uzantılar: WL6 (Wolf3D tam), WL1 (shareware),
SOD, SD2/SD3 (SoD görev 2/3; yalnız GAMEMAPS, MAPHEAD, VSWAP — gerisi
SOD'dan). Ayrıca DEMO*, ENDART*, HELPART (WL6) olabilir.
Linux'ta motor küçük harfli ad açar (`vswap.wl6`); Windows'ta fark etmez.

Ölçülen düzenler:

| Veri | VSWAP chunk | spriteStart | soundStart | sprite | VGA chunk | AUDIO chunk | MAPHEAD |
|---|---|---|---|---|---|---|---|
| Wolf3D WL6 (Steam) | 663 | 106 | 542 | 436 | 149 | 288 | 402 B (100 ofset) |
| SoD | 666 | 134 | 555 | 421 | 169 | 267 | 402 B |
| SD2 / SD3 | — | — | — | — | (SOD'unki) | (SOD'unki) | 86 B (21 ofset) |
| Weltuntergang | 703 | 134 | 586 | 452 | 149 | 288 | 242 B (60 ofset) |

VGA chunk = VGAHEAD boyutu / 3 − 1; AUDIO chunk = AUDIOHED boyutu / 4 − 1.
Motor VGAGRAPH ve AUDIOT parça sayılarını derlemede sabitler
(gfxv_wl6.h / audiowl6.h vb.); sayısı farklı veri menü/HUD/müziği bozar.

### 1.1 MAPHEAD + GAMEMAPS
- MAPHEAD: `u16 RLEWtag` (0xABCD), sonra `u32 ofset[N]` (N = (boyut−2)/4,
  en çok 100; 0 ya da 0xFFFFFFFF = harita yok), N=100 ise ardından ek
  baytlar olabilir (tileinfo) — wolfdata bunları `extra` olarak korur.
- GAMEMAPS başı "TED5v1.0". Her harita başlığı (ofsette): `u32 düzlem
  başı[3]`, `u16 düzlem uzunluğu[3]`, `u16 genişlik`, `u16 yükseklik`,
  `char ad[16]`, sonra "!ID!" (yazarken).
- Düzlem: önce Carmack, sonra RLEW. Carmack bloğunun ilk `u16`'sı açılmış
  bayt sayısı. Etiketler: üst bayt 0xA7 = NEAR (sayı, 1 bayt geri), 0xA8
  = FAR (sayı, u16 mutlak ofset); sayı 0 ise kaçış (bir sonraki bayt alt
  bayt). RLEW: ilk word düzlemin bayt boyutu; `tag, sayı, değer` tekrar.
- Düzlem 2 kullanılmıyor (karşılaştırmada atlanıyor).
- MAPTEMP (TED5 çıktısı): yalnız RLEW, Carmack yok.
- Motor yalnız 64x64 harita açar. SD2/SD3 ve Welt'in kısa MAPHEAD'leri
  motorda sorunsuz (motor kendi harita sayısı kadar okuyor).
- wolfdata `SaveMaps` geri referanssız Carmack yazar (dosya ~2 kat büyük,
  motorda test edildi).

### 1.2 VSWAP
- Başlık: `u16 chunks, u16 spriteStart, u16 soundStart`, `u32 ofset[chunks]`,
  `u16 uzunluk[chunks]`, veri. Ofset 0 = boş sayfa.
- **Motor sayfa boyutunu ofset farkından hesaplar** (sonraki sayfa boşsa
  kayıtlı uzunluk). Orijinal dosyadaki dolgu baytları sayfanın parçası
  sayılır. Yeniden yazarken dolgu koyma (dijital seslerde gürültü olur).
- Son sayfa: dijital ses bilgi tablosu.
- Duvar: 64x64, **sütun sütun** (x*64+y). Duvar kodu t için:
  `vertwall = (t−1)*2` (açık, x yüzeyleri), `horizwall = (t−1)*2+1` (koyu).
- Kapı sayfaları: `DOORWALL = spriteStart − 8`. Vanilla: normal +0, kilitli
  (1-4) +6, asansör +4; dikey yüzde +1 [dikey +1 kuralı vanilla için
  emin değilim; editör öyle çiziyor]. Kapı yanı (çerçeve) +2/+3.
  Weltuntergang farklı (bkz. reverse-engineering.md: asansör +5, kilit 6 +4).
- Sprite (t_compshape): `u16 leftpix, rightpix`, `u16 dataofs[right−left+1]`;
  her sütun komut listesi: üçlü word `(bitiş*2, kaynak ofseti, başlangıç*2)`,
  0 ile biter; piksel = sprite_baytları[kaynak + y] (kaynak işaretli int16).

### 1.3 VGAGRAPH
- VGAHEAD: chunk başına 3 bayt ofset (0xFFFFFF = boş).
- Chunk: `u32 açılmış uzunluk` + Huffman verisi. VGADICT: 255 düğüm × 2 u16
  (bit0, bit1); kök düğüm 254; < 256 yaprak (bayt), ≥ 256 düğüm−256.
  Bitler bayt içinde düşükten yükseğe.
- Fontlar chunk 1 ve 2 (STARTFONT=1, WL6 ve SoD'da aynı): `s16 yükseklik`,
  `u16 konum[256]`, `u8 genişlik[256]`, glifler satır satır (satır adımı =
  glif genişliği), sıfır olmayan = boyalı. Küçük font yüksekliği 10, büyük 13
  (WL6). Fontta yalnız ASCII var.
- Chunk 0 = resim tablosu (boyutlar). Welt'te kayıtlı uzunluk yanlış.

### 1.4 Palet
- `splitwolf/wolfpal.inc`, `sodpal.inc`: `RGB(r,g,b)` 6 bitlik değerler.
- Menü renkleri (wl_menu.h): Wolf3D BORDCOLOR 0x29, BKGDCOLOR 0x2d, DEACTIVE
  0x2b, BORD2COLOR 0x23; SoD 0x99 / 0x9d / 0x9b / 0x93; TEXTCOLOR 0x17,
  HIGHLIGHT 0x13, READCOLOR 0x4a. Zemin rengi 0x19.
- Tavan renkleri: `wl_draw.cpp` vgaCeiling (Wolf3D 60 değer, SoD 21);
  editörde `View3D::CeilingColour` kopyası.

---

## 2. Harita kodları (vanilla motor)

### 2.1 Düzlem 0 (duvar/zemin)
| Kod | Anlamı |
|---|---|
| 0 | geçersiz (zemin sayılır ama alan yok → kullanma) |
| 1-63 | duvar (MAXWALLTILES 64); 21 = asansör şalteri (ELEVATORTILE) |
| 90-101 | kapı: çift = dikey (duvarlar kuzey/güney), tek = yatay; kilit = (t−90)/2: 0 normal, 1 altın, 2 gümüş, 3-4 [kullanılmıyor, emin değilim], 5 asansör |
| 102/103 | yalnız Weltuntergang: Kuki'nin yeni kapısı |
| 106 | AMBUSHTILE: üstündeki düşman ses duymaz |
| 107 | AREATILE = ilk alan **ve** ALTELEVATORTILE: şaltere buradan basılırsa gizli bölüm |
| 108-143 | zemin alanları (NUMAREAS 37 = 107..143); ses alanlar arasında kapılarla geçer |

### 2.2 Düzlem 1 (nesne)
| Kod | Anlamı |
|---|---|
| 19-22 | oyuncu başlangıcı: K, D, G, B |
| 23-74 | statik nesneler (wl_act1.cpp `statinfo[]`; kod−23 = indeks). SplitWolf bazılarını değiştirmiş: 23 su birikintisi (`bo_puddle`), 24/58 varil, 49 rampage mermisi [24/58/49'un SplitWolf modlarındaki davranışı ayrıntılı incelenmedi] |
| 90-97 | devriye dönüş okları (doğu, KD, kuzey, KB, batı, GB, güney, GD) |
| 98 | PUSHABLETILE: itilebilir duvar (duvarın üstüne) |
| 99 | EXITTILE: oyun sonu karesi |
| 108-115 / 144-151 / 180-187 | asker: bekler (+0..3) / devriye (+4..7); kolay/orta/zor katmanı +36 |
| 116-123 (+36, +72) | subay |
| 126-133 (+36, +72) | SS |
| 134-141 (+36, +72) | köpek |
| 216-223 / 234-241 / 252-259 | mutant (katman +18) |
| 124 | ölü asker |
| Wolf3D: 214 Hans, 197 Gretel, 215 Otto, 179 Fettgesicht, 196 Schabbs, 160 sahte Hitler, 178 Hitler, 224-227 hayaletler | |
| SoD: 125 Trans, 142 Übermutant, 143 Wilhelm, 161 Ölüm Şövalyesi, 106 Spectre, 107 Ölüm Meleği | |

- Yön: kod − taban = 0 doğu, 1 kuzey, 2 batı, 3 güney.
- Zorluk: zor seçilince üç katman da çıkar, orta ilk ikisi, kolay yalnız ilki.
- Sprite numaraları editörde `tools/editor/tables_*.inc` (motor
  başlıklarından üretildi, `gen/gen.sh`). WL6: asker S_1 = 50; SoD farklı.
- Weltuntergang kodları farklı: reverse-engineering.md §4.

### 2.3 Bölüm numarası
`--tedlevel N`: Wolf3D N = (bölüm−1)*10 + (kat−1) (E6F10 = 59); SoD 0..20.
Wolf3D'de her bölümün 9. katı (indeks 8) boss, 10. (indeks 9) gizli.
SoD: boss indeksleri 4, 9, 15, 17, 20; gizli 18, 19 [listeyi oyun adlarından
çıkardım, editör/koleksiyon buna göre; doğrudan oyunda doğrulanmadı].

---

## 3. Motorun davranışı (bulgular)

- **MAXACTORS 1000** (wl_def.h; eskiden 250), `objcount` global (wl_def.h'de
  extern). Düşman kopyaları `objcount >= MAXACTORS − 100` olunca durur
  (wl_act2.cpp). GetNewActor yer bulamazsa oyun "No free spots in objlist!"
  ile kapanır. Kayıtta aktör indeksi `0x8000 | indeks` (u16) olarak
  saklanır → 32767'ye kadar güvenli.
- MAXSTATS 1500, MAXDOORS 64 (fazlası oyunu durdurur).
- **SpawnPlayer** (wl_agent.cpp): 2-4. oyuncular başlangıç çevresindeki 7x7
  desenden (`NextPlayerSpawnTile`, 49 kare) yer alır. Önce (24 Aralık'tan
  beri) başlangıçtan yürünerek ulaşılabilen kare (`SpawnReach`: tilemap 0
  ya da kapı biti 0x80, 4 kare içinde), yoksa eski kural (boş kare, kod 0 /
  başlangıç / geçilebilir statik). Hiç yoksa oyun "Cannot find player
  spawn tile" ile kapanır.
- `tilemap[x][y]`: duvar kodu, kapıda `kapıno | 0x80`, boşta 0.
- Oyun mantığı görüntüye bağlı: GunAttack `visflags` kullanır, GetBonus
  çizimden çağrılır → internet oyununda sabit iç düzen şart.
- Oyunun kendi rastgelesi `US_RndT()` (rndtable + rndindex, durum hash'inde).
- SplitWolf'un `CalcTics`'i internet oyununda sabit adım (FRAME_TICS 1).
- Weltuntergang dışında SplitWolf ekstraları (tank, MG42 vb.) duruyor;
  yerleşimi `lwSpawnSeed` ile.

---

## 4. Kayıtlar

- Dosya: ilk 32 bayt başlık (ad), sonra `LWMP_SaveTheGame`: `int
  instanceNum, int numPlayers, int layout`, görüntü boyutları,
  `pixelangle[screenWidth]` ... (id_lwmp.cpp ~4063). Bu yüzden kayıt
  **düzene ve çözünürlüğe bağlı**.
- Düzen enum'u: 0 1x1, 1 2x1, 2 1x2, 3 3x1, 4 1x3, 5 2x2, 6 4x1, 7 1x4.
  Launcher bölünmüş ekran kaydını ofset 36 (oyuncu) ve 40 (düzen) okuyarak
  açar.
- Bölünmüş ekran kaydı: `savegam0..9.<ext>`; internet: `netgame0..9.<ext>`
  (`NetUseSaveSlots`). Çalışma klasörüne yazılır (mod klasörü ise oraya).
- Resync dosyası: `net-resync.sav`.
- Silah-kalır bitleri statik nesne bayraklarında → kayıtla korunur.
- Eski sürümlerle yapılmış kayıtlar test edilmedi.

---

## 5. İnternet oyunu (lw_net.cpp)

- UDP, varsayılan port 41500 (`--netport`), MAGIC "SWN1" (0x314e5753),
  PROTOCOL 5. Paketler: HELLO, WELCOME, GO, CMD, PING, BYE, PAUSE, SAVE,
  FILEREQ, FILEDATA, SYNC, SYNCACK, START, RSREQ, RSDATA, RSDONE.
- HELLO: protokol, `BuildId` (FNV("SplitWolf-net " __DATE__ " " __TIME__ +
  varyant)), `DataHash` (maphead+gamemaps+vswap). Farklıysa WELCOME
  reddeder (WS_PROTOCOL / WS_BUILD / WS_DATA / WS_FULL). **lw_net.cpp her
  derlendiğinde BuildId değişir** → arkadaşlarla birebir aynı exe şart.
- NetCmd 8 bayt: `int16 turn, int16 move, uint32 buttons` (bit 0..NUMBUTTONS−1
  düğmeler; Welt'te bit 24/25 = 5/6 tuşları; bit 30 = NETCMD_RESYNC).
- Girdi f + gecikme karesi için yakalanır; her paket onaylanmamış girdileri
  tekrar eder (MAXSEND 64, RING 512). P_CMD'nin sonunda u16 "bekleme sayacı".
- Durum hash'i her 35 karede (FNV-1a: oyuncular, aktörler, statikler,
  kapılar, rndindex).
- Resync: hash farkı → resync biti → aynı karede dur → host kaydı
  FILECHUNK 1024 ile gider → ikisi yükler; sonraki `MAXDELAY + 1` karedeki
  istekler atılır; dakikada 4 → oturum biter.
- Uyarlanan gecikme: MINDELAY 2, MAXDELAY 12; rtt EMA (onaylardan, < 1000 ms),
  sapma; yarım rtt + sapma + pay → kare (1 kare = 14.29 ms). Artış soğuması
  140 kare, azalış soğuması 700 kare, taban 60 s. Her değişiklik
  net-log.txt'ye nedeniyle.
- STUN (RFC 5389): stun.l.google.com:19302 ve stun.cloudflare.com:3478
  (yedek stun1.l.google.com:19302), oyunun kendi soketinden; iki sunucunun
  cevabı karşılaştırılıp NAT türü kabaca söylenir. `SW_STUN` test için.
- Dosyalar (oyun klasöründe): `net-log.txt` (10 sn'de bir bekleme/rtt
  satırı), `net-code.txt` (kod), `last-error.txt` (hata), `net-resync.sav`.
- Seçenekler: `--host`, `--join [adres[:port]]`, `--peer adres` (host,
  delme için), `--netport`, `--netdelay`, `--netcode` (yalnız kod + NAT
  kontrolü), `--loadslot N`, `--netview N` (test), `--noaspect`.
- İnternet oyunu her zaman 2 oyuncu, 2x1, 1280x400 iç çözünürlük.

---

## 6. Co-op (lw_coop.cpp)

- `--coop classic|light|balanced|hard`, `--weaponstay 0|1`, `--teamexit 0|1`
  (host'unkiler karşıya gider). Sayılar kararlar.md §3.
- Silah kalır: `FL_STAT_TAKEN(p) = 0x01000000u << p`; GetBonus'ta bit yalnız
  oyuncu silaha hâlâ sahipse engeller (`bestweapon_mp` / Welt `hasrifle_mp`).
- Takım çıkışı: yaşayan herkes şaltere Chebyshev 5 kare içinde olmalı;
  mesajlar "WAIT FOR P2 AT THE EXIT" / "P1 IS WAITING AT THE EXIT".
- Ortak can sayacı 3, anahtarlar ortak (`LWMP_REPEAT` ile herkese).
- Test fonksiyonları (`NET_TEST`): `CoopExitTest`, `CoopWeaponTest`
  (global isim alanında; lw_net.cpp `::` ile çağırır).

---

## 7. Bölünmüş ekran ve overlay

- SplitWolf LWMP: oyuncu başı durum `x_mp` (`LWMP_VAR`), `LWMP_REPEAT(c)`
  bütün oyuncuları sırayla etkin yapar; 320x200 sanal koordinat
  (`LWMP_GetVirtualCoordX` vb.). `LWMP_MAX_PLAYERS` 4.
- Düzen: 2 kişi `2x1`, 3-4 kişi `2x2`, `--res 640 400`.
- Overlay (lw_overlay.cpp): oyuncu başı mod 0 küçük / 1 büyük / 2 kapalı;
  küçük = min(görüntü genişliği %30, yüksekliği %38), büyük = %55 / %60;
  takım haritası etkinken köşe haritası varsayılan kapalı. 3 oyuncuda boş
  çeyrekte "TEAM MAP" (`LW_DrawTeamMap`). Oyuncu rengi
  `player_shade_mp − 1` → COLORREMAP_SHADE (yeşil, gri, kırmızı, sarı,
  açık mavi, koyu mavi, mor, kahverengi).
- `bt_minimap` düğmesi: klavye PgUp / X / Keypad 2 / < (dört kontrol
  şeması), fare 3. tuş, gamepad Back; Tab internet oyununda yerel oyuncuyu,
  bölünmüş ekranda herkesi değiştirir. H: gizli duvarlar.
- Kendi testim: WELT_MAPALL bütün haritayı açık gösterir.

---

## 8. Launcher (tools/launcher/launcher.c)

- Kök = exe'nin klasörü. `games\*\game.ini`, `mods\*\`, `launcher.ini`.
- game.ini anahtarları: `exe, args, ext, check, episodes, maps, order,
  modbase (1 = modlar bunun üstüne kurulur), group (missionpacks),
  episodeN` (bölüm adları). Bir oyun `check` dosyası ve exe'si varsa listelenir.
- Mod klasörü listelenir: içinde ana oyunun uzantısıyla VSWAP ya da
  GAMEMAPS varsa; görünen ad `mod.ini [mod] name=` + "(Ana oyun)".
- Başlatırken modda eksik veri dosyaları ana oyundan kopyalanır
  (`CompleteMod`, üzerine yazmaz). Oyun mod klasöründe çalışır,
  `--splitdatadir <ana oyun>\lwmp` verilir.
- Üretilen komut: bölünmüş `--split N --splitlayout 2x1|2x2 --res 640 400`;
  internet `--host` / `--join`; yeni oyun `--tedlevel N --easy|...`; kayıt
  `--loadslot N`; `--coop P --weaponstay 0|1 --teamexit 0|1`; `--windowed`.
  Katılan taraf seviye/kural göndermez (host belirler).
- launcher.ini (UTF-16 değil, ANSI/Win32 profile): `game, group, mode
  (0 bölünmüş, 1 host, 2 katıl), players, episode, map, difficulty, profile,
  weaponstay, teamexit, fullscreen, language (0 TR, 1 EN), more`.
  Kullanıcının dosyasında eski sürümden `start=0` gibi artık okunmayan
  anahtarlar var.
- "Devam et": son ayarlar + o oyun/modun en yeni kaydı (dosya tarihi).
- Araçlar: `wolfmod.exe` / `splitwolf-editor.exe` modbase=1 bir oyunun
  klasöründe aranır. wolfmod konsolsuz çalışır, stdout pipe'tan okunur;
  son satırdaki `@select <klasör> <bölüm> <harita>` launcher'da seçilir,
  kutuda gösterilmez. Çıkış kodu 0 tamam, 2 uyarılı, 1 eklenmedi.
  Editör kapanınca listeler yenilenir.
- Esc (IDCANCEL) launcher'ı kapatır, Enter (IDOK) başlatır
  (IsDialogMessage) [kullanıcıda denenmedi].
- Pencere DPI farkında, boyu görünen satırlara göre değişir.

## 9. wolfmod (tools/wolfmod)

- `wolfmod import|addmap|info <zip | klasör | veri dosyası> <launcher kökü> [--en]`.
- Kaynak: zip (miniz, bellekte; iç içe 2 seviye zip), klasör (4 seviye),
  tek dosya (klasörü). 64 MB üstü dosya atlanır. Veri kümesi en çok
  dosyası olan uzantı; aynı ad iki yerde varsa daha sığ olan.
- Ana oyun: WL6/WL1/WL3/WJ6 → Wolfenstein 3D; SOD/SD1/SD2/SD3/SDM → SoD.
  Dosyalar ana oyunun uzantısıyla yazılır.
- Parça kuralları: harita her zaman (boş yerler ana oyundan, 64x64 olmayan
  değiştirilir); duvar her zaman; sprite: sayı eşit → mod; farklı → aynı
  yerde/kaymış eşit sayısına göre (kanıt yoksa uyarı); eksikse sonu ana
  oyundan; ses her zaman; VGA/AUDIO parça sayısı eşitse. Uyumluluk:
  1 tam, 2 kısmen (parça orijinal kalıyor), 3 kısmen (kendi EXE'si var).
- Çıktı klasörü `mods\<ASCII ad>[ 2]\`: veri, okunur metinler, `orijinal\`
  (EXE, diğer dosyalar, modun orijinal veri dosyaları), `mod.ini`,
  `UYUMLULUK.txt` (UTF-16LE).
- mod.ini: `[mod] name, base, compat, source`; koleksiyonda ayrıca
  `kind=collection` ve `[maps] yer = kaynak | harita adı`.
- addmap: ana oyundan farklı haritalar "yeni" sayılır (ad hariç plane 0/1
  karşılaştırması). >8 yeni harita ya da farklı VSWAP → import'a yönlenir.
  Aynı harita koleksiyonda varsa tekrar eklenmez.
- Kod: `wolfdata` (dosya G/Ç, UTF-8 yollar, Windows'ta geniş API),
  `wolfcommon` (Base, INI, koleksiyon, CompleteFolder), `wolfmod.cpp`.

## 10. Harita editörü (tools/editor)

- 800x500 tuval (8 bit palet), pencere tam sayı katı ölçekli, mantıksal
  boyut SDL'de. Kök: `--root`, yoksa exe'nin iki üst klasörü.
- Kaynaklar: Haritalarım (koleksiyon), orijinal oyun (salt okunur → Farklı
  kaydet koleksiyona), modlar (yerinde kaydet, ilk kayıtta `.yedek`),
  `--import` dosyası, yeni harita (duvarla dolu, ortada 10x8 oda, başlangıç
  ve kuzey duvarda şalter).
- Modun kendi VSWAP'ı varsa duvar/sprite oradan, font ana oyundan.
- Kontroller (`mapcheck.cpp`): geçersiz kod, kenar, başlangıç sayısı/yeri,
  2-4. oyuncu yeri (motorla aynı kural), şalter + çevresinde 4 kişilik yer,
  başlangıçtan çıkışa yol (kapı ve itilebilir duvar açık sayılır), kapı
  iki yanında duvar, nesne duvarda, kapı > 64, düşman kopyası yeri,
  4 kişi dengeli tahmini (bekleyen × 3.9) > 900.
- 3D (`view3d.cpp`): 320x200 ışın izleme, ×2; kapılar karenin ortasında;
  kapı yanı çerçeve dokusu; tavan rengi bölüm yerine göre; kapılardan
  geçilebilir.
- Test: koleksiyon/mod klasörünü ana oyundan tamamlar ve
  `exe args --split N ... --tedlevel yer --<zorluk> --coop balanced
  --weaponstay 1 --teamexit 1 --splitdatadir <ana>\lwmp` başlatır;
  `EDITOR_DRYRUN` komutu yalnız yazdırır.
- Türkçe harfler fonta çizilir (`AddLetters`); SplitWolf'un lwmp'deki
  eşyaları palette gizli.

## 11. Derleme zinciri

- Betikler Linux'ta ve Windows'ta Git Bash'te çalışır; ortak başlangıç
  `tools/env.sh` (Python'u bulur, `JOBS`).
- Windows: `python -m ziglang c++ -target x86-windows-gnu` (32 bit),
  SDL2 2.30.11 + SDL2_mixer 2.8.1 mingw (`~/.cache/splitwolf-sdk`),
  `-std=gnu++14 -O2 -w`, `JOBS` iş paralel. `--test`: test kancalı sürüm. Exe'ler UCRT api-set DLL'lerine
  bağlı (Windows 10/11'de var). zig önbelleği değişmeyen dosyaları
  yeniden derlemiyor (dört varyant ~30 sn sürebildi).
- Launcher: `x86-windows-gnu`, `-municode -Wl,--subsystem,windows`,
  `launcher.rc` (ikon + manifest), user32/gdi32/comctl32/comdlg32/shell32.
- wolfmod: konsol exe, `-municode` (wmain), statik; editör: SDL2main,
  `--subsystem,windows`.
- Linux test: g++, `pysdl2-dll` kütüphanesi, `$SDLINC` başlıkları,
  `-DWELT_TEST -DNET_TEST`. Bu ortamdaki başlıkların
  (`~/.cache/splitwolf-sdk/linuxinc`) nereden geldiği kayıtlı değil
  [emin değilim; muhtemelen SDL kaynak paketinden].
- Export: `unifdef`, yoksa `tools/unifdef.py` (24 Aralık 2026: çıktısı
  gerçek unifdef'in ürettiği vanilla repodaki `splitwolf/` ile aynı).
- `lwmp\` klasörü repoda yok: SplitWolf'un Windows paketinden geldi
  (bu ortamda `/home/claude/out/SplitWolf-win32/lwmp`; kullanıcıda
  `games\wolf3d\lwmp\`) [ilk indirme yerini doğrulamadım].

## 12. Test kancaları (yalnız test sürümü: build-linux-test.sh ya da build-win.sh --test)

| Değişken | Etkisi |
|---|---|
| `WELT_SHOT=f.bmp`, `WELT_SHOT_MS`, `WELT_FRAMES` | o anda kare kaydet ve çık |
| `WELT_KEYS="ms:keycode,..."` | zamanlı tuş basışı |
| `WELT_POS="x,y,açı"`, `WELT_GIVE=slot` | oyuncu 1'i yerleştir / Welt eşyaları |
| `WELT_MAPALL` | overlay bütün haritayı gösterir |
| `WELT_SAVEAT=ms` | bölünmüş ekranda o anda 2. yuvaya kaydet |
| `NETT_MODE=record|replay`, `NETT_FILE`, `NETT_HASH`, `NETT_FRAMES`, `NETT_TICS`, `NETT_SEED`, `NETT_DUMP`, `NETT_DUMPFILE` | determinizm düzeneği (lw_nettest.cpp) |
| `NETT_MONKEY=1` | internet oturumunda rastgele girdi |
| `NETT_LOSS=%`, `NETT_LAG=ms`, `NETT_JITTER=ms` | paket kaybı / gecikme |
| `NETT_DESYNC=kare` | bir tarafın durumunu boz (resync testi) |
| `NETT_CODE="ms@kod"` | bağlantı ekranına kod yaz + Enter |
| `NETT_EXITTEST`, `NETT_EXITFAR`, `NETT_WEAPONTEST` | co-op kural testleri |
| `SW_STUN=ip:port` | STUN sunucusu yerine (fake-stun.py) |

Vanilla repoda WELT_* adları SW_* olur.

### 12.1 Küçük test programları (tools/test/*.cpp)

`tools/test/build-tools.sh` hepsini `build/test-tools/` altına derler (Windows
zig, `linux` ile g++). wolfmod ve editörün kodunu kullanırlar, veriyi yalnız
okurlar. Argüman eksikse kullanım yazar. Resimler PPM:
`tools/test/topng.py x.ppm x.png` (paket gerekmez).

| Program | Ne yapar |
|---|---|
| `t MAPHEAD GAMEMAPS CIKIS_KLASORU` | haritaları yaz/oku, "diff 0" beklenir; veri setinin parça sayıları |
| `v VSWAP` | VSWAP'ı yeniden kur, "diff 0" beklenir (same=0 normal, yapilacaklar.md C) |
| `mk MAPHEAD GAMEMAPS CIKIS_KLASORU EXT 0,1,...` | verilen yuvalardan "Custom k" test haritaları (addmap kaynağı) |
| `cnt MAPHEAD GAMEMAPS` | 4 kişide 200 aktörü aşan haritalar (WL6'da en kötü 37, ~710) |
| `s VSWAP_ORIJINAL VSWAP_MOD` | sprite'lar aynı yerde mi, kaymış mı; aynı duvar sayısı |
| `dump VERI_KLASORU EXT cikis.ppm` | editörün palet, font, duvar ve sprite okuyucusu tek resimde |
| `v3 VERI_KLASORU EXT BOLUM cikis.ppm` | 3D önizleme, oyuncu başlangıcından (BOLUM 0'dan) |
| `chk MAPHEAD GAMEMAPS w\|s` | bütün haritalarda co-op kontrolü (w = WL6, s = SoD) |

`tools/test/shot2.sh`: internet oyunu, iki süreç, birinin ekran görüntüsü.

Sahte kökler `Arsiv\gelistirme\test-programlari\test-kokleri\` (oyun verisi
içerir, repoya girmez): `build/test-kokleri/`'ye kopyalanıp orada kullanılır.
`wroot` küçük bir launcher kökü (`--root` için), `wsrc` wolfmod kaynakları.
`build/wolfmod.exe info build/test-kokleri/wsrc/onemap build/test-kokleri/wroot`.

## 13. Kullanıcının bilgisayarı

- Windows. Bölünmüş ekranda bir oyuncu klavyede, diğeri PS4/PS5
  kumandasında oynuyor.
- Proje klasörü `C:\Users\Omen\Desktop\Wolfenstein 3d Coop Proje\`:
  `Wolf3D-Coop\` (oyun, bkz. CLAUDE.md), `Arsiv\` (eski Wolf3D-Online-Coop
  ve Weltuntergang-Coop klasörleri), `Wolf3D-Coop-arkadas.zip`,
  `Wolf3D-Online-Coop-test.zip`, `Wolf3D-Online-Coop.zip`.
- Steam: `C:\Program Files (x86)\Steam\steamapps\common\Wolfenstein 3D` ve
  `...\Spear of Destiny` (bu oturumlarda salt okunur bağlı).
- Masaüstünde "Wolf3D Co-op.lnk" (klasör düzenleme .bat'ı yaptı).
- Kullanıcının launcher.ini'sinde `language=1` (İngilizce) görüldü.

## 14. Weltuntergang

Ayrıntı: `docs/reverse-engineering.md` (exe, adresler, kodlar, kurallar) ve
`docs/MODDING.md` (portun yapısı). Kısa:
- Exe: 491,157 bayt, 27 Şubat 2002, TDINFO v3.10 (545 fonksiyon, satır
  bilgisi). 53 fonksiyon değişmiş, 2 yeni (`SpawnMecha`, `T_MechaFire`).
- Araçlar: `tools/tdinfo.py`, `disasm.py` (capstone 16 bit), `compare_src.py`,
  `functions.py`, `kuki_states.py`, `sw_states.py`, `vswap.py`,
  `vgagraph.py`, `maps.py`.
- Üretilmiş dosyalar: `welt_states.inc` (Kuki'nin state'leri ve can
  tablosu, `WeltPatchStates()`), `welt_art.h` (Kuki'nin yeniden çizdiği
  sprite/resimler, lwmp sanatını engeller).
- 16 yeni sprite VSWAP 436-451, enum'da `SPR_WELT_*` (SplitWolf
  spritelarından sonra), `PM_GetSprite` geri eşler.
- Motosiklet bölümleri E5F9/E6F9: Kuki `ControlMovement`, `ClipMove`,
  `TryMove`, `VictoryTile`'ı değiştirmiş (`addspeed` 0x4a34); yapılmadı.

## 15. Geliştirme arşivi ve çökme adresi

`C:\Users\Omen\Desktop\Wolfenstein 3d Coop Proje\Arsiv\gelistirme\` — repoya
girmeyen geliştirme dosyaları. Yalnız okunur (yeni .pdb'ler hariç); her
klasörde ayrıntılı OKU.txt var.

| Klasör | İçinde |
|---|---|
| `pdb\` | exe'lerin hata ayıklama sembolleri. Doğrudan klasördekiler 24 Aralık 2026 derlemesi (oyun klasöründeki exe'ler) ve 16 Aralık'ın `_full` sürümü; sonrakiler `pdb\<tarih>\` altına. OKU.txt'de exe/PDB kimlikleri (GUID, SHA-1) |
| `test-programlari\` | `kaynak-kod\` (repoya alındı: `tools/test/`), `test-kokleri\` (oyun verisi içeriyor) |
| `analiz\` | Weltuntergang tersine mühendislik ara çıktıları: Kuki'nin fonksiyonlarının sökümü (.asm), state/sprite/resim tabloları, `kuki_sip.json`. Çoğu `tools/*.py` ile yeniden üretilir |
| `paket\` | arkadaş paketinin tarifi ve `paket-icerigi.txt` (`make-package.sh --list` bunu okur) |
| `kaynak\` | `lwmp.zip` (SplitWolf'un çok oyunculu sanatı, 2308 dosya), `icon.png` (repoda: `tools/launcher/icon.png`) |

**Çökme adresini fonksiyon adına çevirmek.** Olay Görüntüleyicisi > Windows
Günlükleri > Uygulama > "Application Error": "Hata veren modül adı" exe,
"Hata uzaklığı" adres. Exe'yi ve **aynı derlemenin** PDB'sini `build/` altında
bir klasöre kopyala, orada:

```bash
llvm-symbolizer --obj=splitwolf-wolf3d.exe --relative-address 0x0004a1b3
```

Çıktı fonksiyon adı + kaynak dosya:satır. Linux'ta denendi. Bu bilgisayarda
`llvm-symbolizer` kurulu değil (zig'in içinde de yok; LLVM kurulumuyla gelir),
Windows'ta denenmedi. Exe yeniden derlenince eski PDB o exe'de işe yaramaz.

**Launcher simgesi:** `tools/launcher/icon.png` (256x256) `icon.ico`'nun kaynağı;
ico'da 16, 24, 32, 48, 64, 128, 256 piksel var. Çevirmek için Pillow gerekir:
`Image.open('icon.png').save('icon.ico', sizes=[(16,16),(24,24),(32,32),(48,48),(64,64),(128,128),(256,256)])`,
sonra `tools/build-launcher.sh`.
