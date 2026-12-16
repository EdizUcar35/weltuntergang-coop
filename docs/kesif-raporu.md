# Weltuntergang – Keşif Raporu (Aşama 0)

Kaynak: Project: Weltuntergang final sürümü, `WOLF3D.EXE` (491 157 bayt, 27.02.2002)
Karşılaştırma: id Software'in yayınladığı Wolfenstein 3D kaynak kodu (`id-Software/wolf3d`)

## 1. Ana bulgu: exe hata ayıklama sembolleriyle derlenmiş

`WOLF3D.EXE` sıkıştırılmamış ve sonunda 182 KB'lık Borland Turbo Debugger bilgisi (TDINFO v3.10) var. İçindekiler:

- 545 fonksiyonun adı, kod adresi ve bayt uzunluğu
- 11 776 satır numarası kaydı: her makine kodu parçasının kaynak dosyadaki hangi satırdan geldiği
- 31 kaynak dosyanın adı ve son değiştirilme tarihi
- Tip bilgileri: enum üyeleri, struct alanları, yerel değişken adları

Bu araçlar `tools/` klasöründe: `tdinfo.py`, `functions.py`, `compare_src.py`, `maps.py`.

## 2. Hangi dosyalar değişmiş

Kaynak dosyaların tarihleri (31 dosyanın 16'sı 1999–2002 arasında değiştirilmiş):

| Dosya | Tarih | | Dosya | Tarih |
|---|---|---|---|---|
| WL_INTER.C | 2002-02-27 | | WL_ACT1.C | 2000-01-21 |
| WL_PLAY.C | 2002-02-27 | | WL_STATE.C | 2000-01-13 |
| WL_AGENT.C | 2002-02-24 | | WL_MENU.C | 2000-01-24 |
| WL_DRAW.C | 2002-02-17 | | ID_US_1.C | 2000-01-02 |
| WL_ACT2.C | 2002-02-10 | | ID_VH.C | 2000-01-02 |
| WL_MAIN.C | 2000-02-04 | | WOLFHACK.C | 2000-01-02 |
| WL_GAME.C | 2000-02-04 | | WL_DEBUG.C | 1999-12-15 |
| WL_TEXT.C | 1999-12-14 | | ID_MM.C | 1999-12-14 |

Geri kalan 15 dosya (ses, grafik, bellek, giriş, ışın çizimi assembly'si) id'nin 1993 tarihli halinde duruyor.

## 3. Hangi fonksiyonlar değişmiş

Her fonksiyonun Kuki'nin kaynağındaki satır aralığı, id'nin kaynağındaki aralıkla karşılaştırıldı.

**Sonuç: 545 fonksiyondan 53'ü değişmiş. Net olarak yaklaşık 690 satır eklenmiş. Bunlardan 2'si tamamen yeni fonksiyon.**

| Modül | Değişen fonksiyon | ~Satır | Öne çıkanlar |
|---|---|---|---|
| WL_AGENT | 18 | 370 | GetBonus +74, ControlMovement +63, CheckWeaponChange +43, T_Attack +40, GunAttack +31, ClipMove +19, TakeDamage +17, durum çubuğu fonksiyonları |
| WL_MAIN | 4 | 61 | DemoLoop +52, NewGame +5 |
| WL_ACT2 | 9 | 55 | Yeni: SpawnMecha, T_MechaFire. Ayrıca SpawnStand öncesine ~52, SpawnGretel öncesine ~24 satır yeni veri eklenmiş, büyük ihtimalle yeni düşmanların durum tabloları |
| WL_DRAW | 5 | 44 | DrawPlayerWeapon +24, VGAClearScreen +13 (zemin/tavan rengi) |
| WL_INTER | 2 | 36 | LevelCompleted +28, Victory +8 |
| WL_MENU | 4 | 33 | Confirm +26, DrawNewEpisode +4 |
| WL_GAME | 3 | 32 | ScanInfoPlane +27 (yeni harita nesneleri) |
| WL_STATE | 3 | 27 | KillActor +17, DamageActor +7 |
| ID_VL | 1 | 12 | VL_Startup |
| Diğer | 4 | 18 | CheckKeys, DebugKeys, SpawnStatic, ShowArticle |

Ayrıntılı liste: `data/fonksiyon-karsilastirma.txt`

**Bu yöntemin sınırı:** Sadece satır sayısı değişen fonksiyonları yakalıyor. Satır sayısını değiştirmeden düzenlenmiş bir fonksiyonu göremez. Bunları tersine mühendislik aşamasında Steam'deki v1.4 exe ile kod düzeyinde karşılaştırarak bulacağım.

## 4. Yeni oyun nesneleri

`statinfo` tablosu exe'den okundu ve enum sırası tip bilgisinden çıkarıldı. Kuki, nesne tiplerine 6 yeni üye eklemiş (`bo_lamp`, `bo_plama`, `bo_armor`, `bo_question`, `bo_drabina`, `bo_gun`). Oyuncu tarafında da yeni değişkenler var: `armor`, `superammo`, `addspeed`, `gotdcg`, `dcgout` ve yeni silah `wp_gun`.

Harita kodları 72–86 olan 15 yeni dekor ya da engel nesnesi var. Bunlar 436–450 numaralı yeni sprite'ları kullanıyor.

| Özellik | Harita kodu | İlk görüldüğü katlar |
|---|---|---|
| Zırh (`bo_armor`) | 63 | B1K1, B1K2, B1K3 … (60 katın 40'ında) |
| Yeni silah (`bo_gun`) | 60 | B1K10, B2K10, B3K10, B4K10, B5K4 … |
| Merdiven/ışınlanma (`bo_drabina`) | 67 | B1K6, B1K7, B1K9, B2K2, B3K2 … **B4K8 (18 adet)** |
| Soru işareti (`bo_question`) | 41 | Merdivenlerle aynı katlarda. Muhtemelen merdivenin hedef noktası |
| Leke (`bo_plama`) | 57 | B1K7, B3K3–K6 |
| 3. anahtar (`bo_key3`, *tahmini*) | 85 | B1K2, B1K3, B1K5 … |
| Lambalar (`bo_lamp`) | 27, 37, 75, 82 | Avize, tavan lambası ve 2 yeni nesne. Davranışı belirsiz |
| Yeni düşman (kod 106) | 106 | B1K7, B1K8, B1K10, B2K1 … |

(B1K3 = 1. bölüm 3. kat. Kod–tip eşlemesi doğrudan exe'deki tablodan okundu. Tip adlarının sırası tip bilgisinden çıkarıldı ve bilinen eşyaların hepsiyle tutarlı. Sadece 3. anahtar tahmini.)

**Motosiklet bir araç nesnesi değil, ayrı bölümler:** Harita adlarından `Motorcycle 1` = **B5K9**, `Motorcycle 2` = **B6K9**. Diğer özel bölümler: **B6K10** "Gallery" ve **B5K6** 5. bölümün boss katı. `ControlMovement`'a eklenen 63 satır ve `addspeed` değişkeni büyük ihtimalle motosiklet sürüşü. Bu co-op açısından iyi haber: iki oyuncunun aynı araca binme sorunu yok, büyük ihtimalle bölüm boyunca ikisi de motosiklet sürüyor.

## 5. Veri dosyaları

- `VGAHEAD`: 150 kayıt, orijinal Wolf3D ile aynı sayı. Grafik yapısı uyumlu.
- `AUDIOHED`: 1156 bayt, orijinalle aynı boyut. Ses sayısı aynı.
- `VSWAP`: 28 yeni duvar dokusu (106 → 134) ve 16 yeni sprite (436 → 452). Haritalar da orijinalde olmayan duvar kodları kullanıyor. SplitWolf'un sprite ve duvar listelerine eklenmeleri gerekiyor.
- `HELPART`, `ENDART1-6`, `DEMO0-3` ayrı dosyalarda duruyor. Bu, id'nin yayınladığı kaynak kodun varsayılan ayarı.

## 6. Güncellenmiş tahmin

Değişiklik dünkü tahminimden belirgin şekilde küçük çıktı. Mod yeni kaynak dosyası eklemiyor, sadece 53 fonksiyona dokunuyor, ve elimizde her fonksiyonun adı, yerel değişkenleri ve satır eşlemesi var.

| Aşama | Oturum |
|---|---|
| Tersine mühendislik (53 fonksiyon, durum tabloları, enum'lar) | 1–2 |
| SplitWolf'ta tek oyunculu çalışan sürüm | 2–3 |
| Co-op uyarlaması (zırh, silah, `superammo` gibi oyuncu başına değişkenler, motosiklet bölümleri) | 2–4 |
| Hata düzeltme | 2+ |

**Toplam:** yaklaşık 7–12 oturum. Testleri haftada birkaç akşam yaparsan takvimde **2–4 hafta**. Dünkü tahmin 4–8 haftaydı.

**Kalan en büyük belirsizlikler:**
1. Satır sayısı değişmeden düzenlenmiş fonksiyonlar (yukarıdaki sınır).
2. Kod 106'daki düşmanın, yeni `SpawnMecha` fonksiyonunun, "tank kullanan subayların" ve "diz çöken askerlerin" hangi harita kodlarıyla geldiği. Yeni durum tabloları bunlar olabilir. `ScanInfoPlane` çözülünce kesinleşecek.
3. Motosiklet bölümlerinin co-op'ta nasıl davranacağı. Bu ancak oynayınca görülecek.
