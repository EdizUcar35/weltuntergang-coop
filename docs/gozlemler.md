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
