# Oyun içi gözlemler (orijinal mod, DOSBox)

16.12.2026 – Ediz'in gözlemleri

| Özellik | Gözlem | Koddaki muhtemel karşılığı | Co-op'ta gerekenler |
|---|---|---|---|
| Motosiklet (B5K9) | Bölüme motosikletle başlanıyor. İleri tuşu basılı tutuldukça motor yavaş yavaş hızlanıyor. Yön okları dönüyor. Duvara çarpınca hızına göre geri sekiyor. Değdiği düşmanlar ölüyor. | `ControlMovement` +63, `ClipMove` +19, `TryMove` +13, `addspeed` | Hız (`addspeed`) iki oyuncu için ayrı tutulacak |
| Kum torbası arkasında asker | Yerinde duruyor, canı normal askerden fazla gibi | Muhtemelen yeni durum tabloları (SpawnStand öncesi ~52 satır) ve harita kodu 106. Henüz doğrulanmadı | Hedef seçimi en yakın oyuncuya göre yapılacak (SplitWolf'ta zaten var) |
| 5. silah | 5 tuşuyla iki elde birer chaingun (çift silah) | `wp_gun`, `bo_gun`, `CheckWeaponChange` +43, `DrawPlayerWeapon` +24, `T_Attack` +40 | Silah her oyuncu için ayrı. Bölünmüş ekranda iki silah çizimi |
| Zırh | Sol alttaki sayaç değişiyor, hasarı emiyor | `gamestate.armor`, `bo_armor`, `TakeDamage` +17, durum çubuğu fonksiyonları | Her oyuncunun panelinde ayrı zırh sayacı |
| Merdiven | Değince büyük ihtimalle ışınlanma. Tek katlı motorda iki kat hissi veriyor (Doom'daki MyHouse.wad hilesine benzer) | `bo_drabina`, `GetBonus` +74. `bo_question` merdivenlerle aynı katlarda, muhtemelen hedef noktası | Işınlanma oyuncu başına. İki oyuncu aynı noktaya düşerse üst üste binmeyi engellemek gerekecek |

## Ortam notu

DOSBox "auto" ayarında Wolf3D'yi 3000 cycle'da çalıştırıyordu, kasmanın sebebi buydu. Ayar `cycles=fixed 30000` olarak değiştirildi.

## Harita kodu → düşman eşlemesi (ScanInfoPlane çözüldü, 16.12.2026)

`ScanInfoPlane`'in atlama tablosu exe'den okundu, sprite'lar VSWAP'tan çıkarıldı.

| Harita kodu | Çağrılan fonksiyon | Gerçekte ne | Kanıt |
|---|---|---|---|
| 216-219, 234-237 | `SpawnStand(en_mutant)` | Kum torbası arkasındaki asker | Sprite 187. B4K4'te 2 adet var, Ediz orada gördü. Mutantın canı normal askerden fazla |
| 220-223, 238-241, 256-259 | `SpawnPatrol(en_mutant)` | Profesör (beyaz önlük) | Sprite 195-235 |
| 106 | `SpawnMecha` (yeni) | Tank (taret içinde subay, gatling) | Sprite 334-344 |
| 224-227 | `SpawnGhosts` | Pac-Man hayaletlerinin yerine: elektrik arkı, alev, bilgisayar, yaralı adam | Sprite 288-295 |
| 178 | `SpawnHitler` | Yeşil üniformalı subay (Hitler slotu yeniden çizilmiş) | Sprite 345-359 |
| 197 | `SpawnGretel` | Beyaz üniformalı ağır silahlı subay | Sprite 385-395 |
| 78 | `SpawnStatic` (`bo_25clip`) | B1K7'deki "pompalı mermisi"ne benzeyen mermi | Sprite 442 |
| 85 | `SpawnStatic` (`bo_key3`) | 3. anahtar (kesinleşti) | Sprite 449 bir anahtar |
| 41 | `SpawnStatic` (`bo_question`) | Taş kapak/kuyu görünümlü nesne. Merdivenin çıkış noktası olabilir | Sprite 20 |

**Açık soru:** Mayınlar. Mutant slotundaki 188-194 numaralı sprite'lar kubbe ve patlama görüntüsünde. Mayın bunlar olabilir.

**Çift chaingun:** Yeni silah sprite'ı yok. `DrawPlayerWeapon`'a eklenen 24 satır chaingun'u iki kere çiziyor olmalı.
