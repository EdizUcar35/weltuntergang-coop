# CLAUDE.md – Wolfenstein 3D co-op projesi (weltuntergang-coop)

## Amaç

Wolfenstein 3D, Spear of Destiny (SoD) ve Kuki'nin Weltuntergang modunu
**birlikte oynamak**: tek bilgisayarda bölünmüş ekran (2-4 kişi) ve
internette iki bilgisayar arasında (sunucusuz, Hamachi'siz). İkinci hedef
**mod ve harita kolaylığı**: mod ekleme, tek harita ekleme, harita editörü.
Motor: SplitWolf (Wolf4SDL çatalı). Sahibi: Ediz Uçar (GitHub EdizUcar35).

İki repo var, ikisi de bu klasörden yürür:
- **weltuntergang-coop** (bu repo, `github.com/EdizUcar35/weltuntergang-coop`):
  her şeyin kaynağı. Weltuntergang'a özel kod `#ifdef WELT` içinde.
- **wolf3d-online-coop**: `tools/export-vanilla.sh` ile **üretilir**, elle
  düzenlenmez. WELT blokları unifdef ile atılır.

## Kullanıcıyla çalışma

- Kullanıcıya **Türkçe**, doğrudan, dolgusuz yaz. Sorun varsa söyle, öneri ver.
- Soracaksan **işin başında** sor; sonra kararını verip ilerle.
- Commit'ler: yazar **`Ediz Uçar <ucar.ediz35@gmail.com>`**, mesajın sonunda
  `Co-authored-by: Claude <noreply@anthropic.com>`. Eski commit'leri
  yeniden yazma. (Kullanıcı yapay zekâ kodunu kendine mal etmek istemiyor,
  ama profilinin tamamen yapay zekâyla yönetiliyor gibi durmasını da
  istemiyor.)
- **Oyun/mod verisi repoya asla girmez** (`.gitignore`: *.WL6, *.SOD, *.SD2,
  *.SD3, *.EXE, *.exe, *.zip). Telif.
- Kullanıcının dosyalarını **silme**, gerekirse taşı. Kullanıcı adına
  şifre yazma.
- Repodaki kod yorumları ve herkese açık belgeler (README, docs/*.md İngilizce
  olanlar) **İngilizce**; kullanıcıya dönük metinler (launcher, OKU-BENI,
  HARITA-REHBERI) **Türkçe + İngilizce**.
- Bölüm adları: E*n*F*m* (E5F9 = 5. bölüm 9. kat).

## Klasör yapısı

```
splitwolf/            motor (SplitWolf, upstream bitbucket linuxwolf6/splitwolf
                      scrubbed_win32 00f9a97) + bütün değişiklikler
  lw_net.cpp          internet oyunu (lockstep, STUN, resync, uyarlanan gecikme)
  lw_netsock.*        UDP soketleri;  lw_netcmd.h  8 baytlık girdi (NetCmd)
  lw_nettest.cpp      determinizm testi (kayıt/oynatma, durum hash'i)
  lw_coop.cpp         co-op kuralları (profiller, silah kalır, takım çıkışı)
  lw_overlay.cpp      köşe haritası, oyuncu listesi, takım haritası
  id_lwmp.*           SplitWolf'un çok oyunculu katmanı (x_mp değişkenleri)
  welt_states.inc, welt_art.h   Weltuntergang için ÜRETİLMİŞ dosyalar
tools/
  build-win.sh        oyun (Windows, zig çapraz derleme)
  build-linux-test.sh oyun (Linux, başlıksız test sürümü)
  build-launcher.sh   tools/launcher/launcher.c -> Wolf3D-Coop.exe (Win32)
  build-wolfmod.sh    tools/wolfmod -> wolfmod.exe (mod/harita ekleme)
  build-editor.sh     tools/editor -> splitwolf-editor.exe (harita editörü)
  export-vanilla.sh   wolf3d-online-coop'u üretir
  launcher/           launcher kaynağı, game.ini, OKU-BENI, HARITA-REHBERI
  wolfmod/            wolfdata (GAMEMAPS/VSWAP okuma-yazma), wolfcommon, miniz
  editor/             editör: wolfgfx, mapinfo, mapcheck, view3d, gen/
  test/               net-pair.sh, make-rundir.sh, fake-stun.py
  patch_crlf.py       CRLF dosyalarda güvenli metin değiştirme
  play/               Weltuntergang game.ini ve eski .bat dosyaları
  vanilla/            wolf3d-online-coop'un README/INSTALL/.bat dosyaları
  *.py                Weltuntergang tersine mühendislik araçları
data/                 analiz çıktıları (fonksiyon listesi, Kuki'nin state'leri)
docs/                 belgeler (aşağıda)
build/                derleme çıktıları (git'te yok)
```

Kullanıcının bilgisayarındaki oyun klasörü (dağıtım düzeni):
`C:\Users\Omen\Desktop\Wolfenstein 3d Coop Proje\Wolf3D-Coop\` →
`Wolf3D-Coop.exe`, `launcher.ini`, `OKU-BENI.txt`, `HARITA-REHBERI.txt`,
`mods\`, `games\wolf3d\` (WL6+SOD+SD2+SD3 verisi, splitwolf-*.exe, wolfmod.exe,
splitwolf-editor.exe, SDL2*.dll, lwmp\, game.ini),
`games\weltuntergang\` (Kuki'nin verisi, splitwolf-welt.exe, game.ini).
Arkadaş paketi: `Wolf3D-Coop-arkadas.zip` (veri yok, ~24 MB).

## Ortam kurulumu (Linux)

```bash
pip install ziglang pysdl2-dll          # Windows çapraz derleyici, Linux SDL kütüphanesi
sudo apt install unifdef libsdl2-dev     # export için; SDL başlıkları (bu ikisi denenmedi)
export SDLINC=/usr/include               # bu ortamda ~/.cache/splitwolf-sdk/linuxinc kullanıldı
```
`build-win.sh` SDL2 2.30.11 ve SDL2_mixer 2.8.1 mingw paketlerini ilk
çalışmada `~/.cache/splitwolf-sdk`'e indirir. Oyun verisi repoda yok: kullanıcının
Steam klasörlerinden ya da `Wolf3D-Coop\games\...` klasöründen gelir. Test
klasörü: `tools/test/make-rundir.sh VERI_KLASORU LWMP_KLASORU CIKIS`
(Linux'ta motor küçük harfli dosya adı açar, betik iki adı da bağlar).

## Derleme

```bash
tools/build-win.sh VERSION_WOLF3D   splitwolf-wolf3d   # WL6
tools/build-win.sh VERSION_SPEAR    splitwolf-sod      # SoD
tools/build-win.sh VERSION_SPEAR_MP splitwolf-sodmp    # SoD görev 2/3 (--mission 2|3)
tools/build-win.sh VERSION_WELT     splitwolf-welt     # Weltuntergang
tools/build-launcher.sh                                # build/Wolf3D-Coop.exe
tools/build-wolfmod.sh [linux]                         # build/wolfmod(.exe)
tools/build-editor.sh [linux]                          # build/splitwolf-editor(.exe)
tools/build-linux-test.sh VERSION_WOLF3D w3d-test      # -DWELT_TEST -DNET_TEST
tools/editor/gen/gen.sh       # wl_act1.cpp/wl_def.h değişirse editör tablolarını yenile
tools/export-vanilla.sh ../wolf3d-online-coop          # sonra o repoda commit + push
```
Windows programları burada çalıştırılamaz (Wine yok/bozuk). Win32 kodu
derlenir ama ancak kullanıcının bilgisayarında denenir.

## Test

```bash
# tek ekran görüntüsü (başlıksız): kare kaydet ve çık (REPO = bu repo)
cd RUNDIR && SDL_VIDEODRIVER=dummy SDL_AUDIODRIVER=dummy HOME=$PWD \
  WELT_SHOT=/tmp/s.bmp WELT_SHOT_MS=5000 $REPO/build/w3d-test --split 4 \
  --splitlayout 2x2 --res 640 400 --tedlevel 0 --nowait --nosound
# internet oyunu, iki süreç, aynı makine: "MATCH (n)" beklenir
tools/test/net-pair.sh build/w3d-test RUNDIR "--tedlevel 0" 1500
tools/test/net-pair.sh build/w3d-test RUNDIR "--tedlevel 0" 2000 "NETT_DESYNC=1500"
# editörün bütün ekranları + kaydet/yükle (sahte launcher klasörüyle)
SDL_VIDEODRIVER=dummy build/splitwolf-editor --root KOK --selftest /tmp/shots
build/wolfmod info|import|addmap KAYNAK KOK [--en]
```
Test kancaları (yalnız test sürümü): NETT_* ve WELT_* ortam değişkenleri,
listesi `docs/teknik-notlar.md`. Her motor değişikliğinden sonra en az:
net-pair MATCH (WL6 ve SoD), değişen ekranın görüntüsü, gerekiyorsa Welt
derlemesi (`VERSION_WELT` Windows derlemesi de derleme kontrolüdür).

## Kurallar

- **Determinizm**: oyun mantığı iki bilgisayarda aynı kalmalı. Duvar saati,
  `rand()/time()`, görüntü boyutu, yerel ayar (ses, ekran) oyun mantığına
  girmez; rastgelelik `US_RndT()` ile. Yeni oyun durumu varsa durum hash'ine
  (lw_nettest/lw_net) ve kayda girmeli. Değişiklikten sonra net-pair çalıştır.
- Ağ paketleri ya da ortak ayarlar değişirse `PROTOCOL` sayısını artır
  (şu an 5). İki tarafın exe'si birebir aynı olmalı (`BuildId` derleme
  tarih/saatini içerir).
- Weltuntergang'a özel her şey `#ifdef WELT` içinde; launcher, wolfmod ve
  editörde "welt" geçmemeli (export betiği durur).
- `splitwolf/` dosyalarının çoğu **CRLF**: sed yerine `tools/patch_crlf.py`
  ya da satır sonunu koruyan düzenleme. `lw_net.cpp` LF.
- Win32 `swprintf`: geniş dizgi için `%ls`. Launcher bağımlılıksız C (Win32).
- mod.ini ve koleksiyon dosyalarını wolfcommon yazar (UTF-16LE); biçimi
  değiştirirsen launcher (`FindMods`) ile birlikte değiştir.
- Kullanıcının PC'sine dağıtım: `build/` çıktılarını `Wolf3D-Coop\` düzenine
  kopyala, arkadaş zip'ini güncelle; ağ protokolü değiştiyse kullanıcıya
  arkadaşlarının da yeni paketi kullanması gerektiğini söyle.
- Bir iş bitince: belgeleri (docs/*.md, OKU-BENI, HARITA-REHBERI) güncelle,
  commit + push, gerekiyorsa export + vanilla commit + push.

## Şu anki durum (24 Aralık 2026)

Çalışıyor ve burada test edildi: bölünmüş ekran 2-4 kişi (harita/HUD
düzeltmeleri, takım haritası), 2 kişilik internet oyunu (STUN + hole
punching, resync, uyarlanan gecikme, protokol 5), co-op kuralları, büyük
bölümlerde düşman kopyası çökmesi düzeldi (MAXACTORS 1000), oyuncular aynı
odada doğuyor, wolfmod (mod/harita ekleme + uyumluluk raporu), harita
editörü (3D önizleme, co-op kontrolü, test düğmesi). Weltuntergang: 60
bölüm oynanıyor, motosiklet bölümleri (E5F9/E6F9) yaya.

**Hiç Windows'ta çalıştırılmadı:** yeni launcher, wolfmod.exe,
splitwolf-editor.exe. İlk iş kullanıcının bunları denemesi ve hataları
düzeltmek. Ayrıntılar: `docs/yapilacaklar.md`.

## docs/ dosyaları – ne zaman okunur

| Dosya | Ne zaman |
|---|---|
| `docs/yapilacaklar.md` | Her oturumun başında: açık buglar, doğrulanmamışlar, sıradaki işler |
| `docs/kararlar.md` | Bir davranışı değiştirmeden önce (neden böyle, neler elendi) |
| `docs/denenenler.md` | Bir çözüm denemeden önce: işe yaramayanlar ve ortam engelleri |
| `docs/teknik-notlar.md` | Dosya biçimi, harita kodu, motor/ağ/launcher iç yapısı, test kancaları |
| `docs/NETPLAY.md` | İnternet oyunu ve co-op kuralları (İngilizce, herkese açık, vanilla'ya da gider) |
| `docs/reverse-engineering.md` | Weltuntergang'ın exe'si, Kuki'nin kodları ve kuralları |
| `docs/MODDING.md` | Weltuntergang portunun yapısı, WELT kodu nerede, export |
| `docs/INSTALL.md` | Herkese açık kurulum/derleme rehberi (Weltuntergang) |
| `docs/TODO.md` | Yalnız yönlendirme (İngilizce): liste `yapilacaklar.md`de |
| `tools/launcher/HARITA-REHBERI.txt` | Harita/mod kullanıcısına dönük rehber (TR/EN) |
