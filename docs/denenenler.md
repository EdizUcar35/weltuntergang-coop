# Denenenler: işe yaramayanlar ve nedenleri

Her madde: ne denendi → ne oldu → ne yapıldı. **[emin değilim]** işaretli
maddeler önceki oturumların özetinden; ayrıntıları kayıtlı değil.

---

## 1. Ortam ve araç engelleri (tekrar deneme, zaman kaybı)

### 1.1 Windows programlarını bulut ortamında çalıştırmak
- **Denendi:** Wine ile launcher'ı (Win32) çalıştırmak.
- **Oldu:** Wine bozuktu (`free(): invalid pointer`); sonra ortamda hiç
  `wine` komutu yoktu.
- **Sonuç:** Launcher, wolfmod.exe ve splitwolf-editor.exe yalnız derleniyor,
  çalıştırılamıyor. Win32'ye özgü kod (CreateProcessW, GetOpenFileNameW,
  pipe ile çıktı okuma, launcher arayüzü) **kullanıcının bilgisayarında**
  denenmeli. Mantığı Linux'ta da çalışan kısımlar (wolfmod, editör) Linux
  derlemesiyle test edildi.

### 1.2 Kullanıcının bilgisayarında program başlatmak (bilgisayar kontrolü)
- **Denendi:** Çalıştır penceresine / kabuğa komut yazmak.
- **Oldu:** Araç politikası yazmayı engelledi ("Do not attempt to work
  around this restriction").
- **Denendi (24 Aralık):** `computer_resolve_access` ile "Wolf3D Co-op"
  uygulamasını bulmak.
- **Oldu:** Bulunamadı (Başlat menüsünde değil, yalnız masaüstü kısayolu var).
- **Sonuç:** Kullanıcının bilgisayarında programı kullanıcı başlatır; .bat
  gerekirse kullanıcı çalıştırır (ör. klasör düzenleme betiği
  `klasor-duzenle-2.bat` öyle çalıştırıldı). Dosya kopyalamak mümkün
  (bkz. 1.3).

### 1.3 Kullanıcının bilgisayarındaki dosyanın üzerine yazmak
- **Denendi:** `device_commit_files` ile mevcut exe'nin üzerine yazmak.
- **Oldu:** Reddedildi: "bu sohbet dosyanın şu anki sürümünü okumadı".
- **Sonuç:** Önce `device_stage_files` ile dosyayı oku, dönen `mtimeMs`'i
  `expectedMtimeMs` olarak ver. Steam klasörleri salt okunur bağlı.

### 1.4 Windows derlemesini arka planda çalıştırmak [emin değilim]
- Bir kez arka planda başlatılan `build-win.sh` hiçbir çıktı vermedi; ön
  planda çalıştırınca derlendi. 24 Aralık'ta arka planda dört derleme
  sorunsuz bitti; neden bir kez olmadığı bilinmiyor.

### 1.5 CRLF dosyalarda `sed`
- **Denendi:** `sed` ile `splitwolf/*.cpp` içinde çok satırlı değiştirme.
- **Oldu:** Eşleşmedi (dosyaların çoğu CRLF). Tersine, LF olan
  `lw_net.cpp`'de CRLF desenli değiştirme de tutmadı.
- **Sonuç:** `tools/patch_crlf.py` (satır sonunu dosyaya göre seçer,
  eşleşme sayısını doğrular).

### 1.6 Linux test sürümünü büyük harfli veriyle çalıştırmak
- **Oldu:** Motor "No Wolf3D Demo data files (*.wl1) found" der (Linux'ta
  `vswap.wl6` gibi küçük harf arar, bulamayınca shareware'e düşer).
- **Sonuç:** `tools/test/make-rundir.sh` iki adı da bağlar.

### 1.7 mingw'de `setenv`
- Editörün testinde `setenv` kullanıldı → zig/mingw derlemesinde yok.
  Bayrak değişkenine çevrildi.

### 1.8 Launcher'da `GetOpenFileNameW`
- `-lcomdlg32` olmadan bağlanmadı; `build-launcher.sh`'a eklendi.

---

## 2. İnternet oyunu

### 2.1 Modemde port yönlendirme [emin değilim]
- Kullanıcının modeminde port yönlendirme için yönetici arayüzüne
  girilmeye çalışıldı; denemelerden sonra arayüz kilitlendi. Bu yüzden
  STUN + hole punching'e geçildi; UPnP denenmedi.

### 2.2 Katılma kodunu ayrı bir soketten almak
- **Denendi:** İlk sürümde kod (genel ip:port) STUN'a oyunun soketinden
  farklı bir soketle soruluyordu (`--netcode` ayrı çalıştırma).
- **Oldu:** Pek çok modem her yeni sokete yeni dış port veriyor; kod
  bayatlıyor, bağlantı kurulmuyor.
- **Sonuç:** Kod oyunun kendi UDP portundan alınıyor ve oyun açıkken
  alınmalı (commit fc55b11).

### 2.3 Kodu konsolda değiştirmek [kısmen emin değilim]
- İlk sürümler kodu konsol penceresinde istiyordu. Launcher oyunu
  konsolsuz başlattığı için ve kullanıcı "Working..." ekranında takılan
  pencereler bildirdiği için [ayrıntı kayıtlı değil] kod değişimi oyun
  penceresine (bağlantı ekranı) taşındı.

### 2.4 70 Hz'de vsync
- **Oldu:** 60 Hz ekranda 70 Hz oyun vsync'le iki tarafı da takılttı.
- **Sonuç:** İnternet oyununda vsync kapalı; bekleme sonrası kareler arka
  arkaya koşturulmuyor.

### 2.5 Fareyi pencere ortasına ışınlamak
- **Oldu:** Pencere oyun ekranı boyutunda değilse "orta" yanlış hesaplandı;
  tam ekranda ve internet oyununda dönüş kesik kesikti.
- **Sonuç:** SDL göreli fare modu; bölme kalanı kareden kareye taşınıyor.

### 2.6 Determinizmi bozan şeyler (test düzeneğiyle bulundu)
- SplitWolf'un rastgele tank/MG42 yerleşimi `srand(time(0))` →
  paylaşılan `lwSpawnSeed`.
- Kendini süreyle ölçen döngüler (`Died()` ölüm dönüşü vb.) duvar
  saatiyle çalışıyordu → lockstep'te `CalcTics` sabit adım.
- Oyun mantığı görüntüye bağlı (GunAttack `visflags`, GetBonus
  çizimden çağrılıyor) → farklı çözünürlükte tekrar oynatma ayrıştı →
  sabit iç düzen 2x1 1280x400.
- Weltuntergang'ın 5/6 tuşları oyun mantığının içinde klavyeyi okuyordu →
  diğer girdilerle birlikte NetCmd'ye kondu. Düğme listesine yeni düğme
  eklenemedi: ayar dosyası listeyi sabit boyutla saklıyor.
- Yüz animasyonu hangi sesin çaldığına bakıyordu; menüdeki çıkış sorusu
  paylaşılan rastgele sayıları tüketiyordu → ikisi de düzeltildi.
- Oyun sonu (game over) menüye ve duvar saatiyle dönen demolara düşüyor →
  internet oyununda oturum biter (oturum yönetimi adımı hâlâ "todo").

### 2.7 Uyarlanan gecikmenin ilk sürümü
- **Denendi:** Yalnız rtt'ye göre gecikmeyi artır/azalt.
- **Oldu:** 7↔8 ve 9↔10 kare arasında salındı (azaltınca karşı taraf
  bekliyor, sonra tekrar artıyordu).
- **Sonuç:** Bekleme sayacı (karşı taraf ≥3/sn beklediyse +1 ve 1 dakika
  taban), azaltmadan önce 10 sessiz saniye ve 12 ms pay. Sonra 60 ms + 20
  ms dalgalanmada 2 → 8 kare, sıfır bekleme; %10 kayıpta 2 → 3.

### 2.8 İnternet kaydını bölünmüş ekranda yüklemek
- **Denendi (24 Aralık):** `netgame` kaydını (1280x400, 2x1) bölünmüş
  ekranda (640x400) `--loadslot` ile açmak.
- **Oldu:** "GetNewActor: No free spots in objlist!" — SplitWolf kayda
  düzeni, oyuncu sayısını, görüntü boyutlarını ve `pixelangle[]`'ı yazıyor;
  farklı düzende yükleme bozuluyor.
- **Sonuç:** Düzeltilmedi; iki kayıt türü ayrı tutuluyor (`savegam?` /
  `netgame?`), launcher bölünmüş kaydı kayıttaki oyuncu sayısıyla açıyor.
  Bölünmüş ekranda yapılmış kaydın yüklenmesi test edildi, çalışıyor.

---

## 3. Bölünmüş ekran ve launcher

### 3.1 Launcher'da 4 oyuncu
- **Oldu:** "Başlat" pencereyi kapatıp geri açıyordu: SplitWolf
  `--split 4`'ü reddediyordu (`numPlayers >= LWMP_MAX_PLAYERS`, bir eksik)
  ve kullanım metnini görünmeyen konsola yazıyordu.
- **Sonuç:** Kontrol düzeltildi; yanlış seçenek mesaj kutusu +
  last-error.txt; launcher çıkış kodunu gösteriyor.

### 3.2 Bölünmüş ekranda ilk harita/HUD düzeni (kullanıcının 24 Aralık
gece testleri)
- 2 kişide köşe haritası çok büyüktü; 4 kişide durum çubuğu küçük ve
  kesikti; harita işaretleri oyuncu renginde değildi; 3 kişide 4. çeyrek
  boştu. Hepsi düzeltildi (kararlar.md 4.3).

### 3.3 Win32 ayrıntıları
- Geniş dizgide `%s` → yanlış metin; `%ls` gerekiyor.
- Lobi metni taşıyordu (US_CPrint genişliği) → sığdırma yardımcıları, font 0.
- `small` adlı değişken Windows başlıklarında makro olabildiği için
  `smallIcon` adı kullanıldı.
- Radio düğmelerinin grup sırası (WS_GROUP) yanlış olunca seçim karışıyordu.

---

## 4. Mod ve harita araçları

### 4.1 MAPHEAD'in 402 bayt olduğunu varsaymak
- **Oldu:** Weltuntergang'ın MAPHEAD.WL6'sı 242 bayt (60 harita), SD2/SD3'ün
  86 bayt (21 harita); yükleyici "okunamadı" dedi.
- **Sonuç:** Ofset sayısı = (boyut − 2) / 4, en çok 100. Yazarken her zaman
  100 ofset (402 bayt) yazılıyor; motor kendi harita sayısı kadarını okuyor.

### 4.2 Sprite sırasını içerik eşitliğiyle bulmak
- **Denendi:** Modun spriteları ana oyununkilerle bayt bayt aynı mı, aynı
  yerde mi / kaymış mı diye sayıp "araya sprite eklenmiş mi" kararı vermek.
- **Oldu:** Weltuntergang'da (436 → 452 sprite, araya ekleme var)
  **hiçbir** sprite birebir aynı değil (Kuki hepsini yeniden çizmiş ya da
  farklı saklamış); yöntem karar veremiyor.
- **Sonuç:** Kanıt yoksa rapor "emin değilim" uyarısı veriyor. Gerçek
  çözüm: şekle göre eşleştirme (sprite sınırları, sütun yapısı) — 2.
  katman işi.

### 4.3 Carmack sıkıştırması olmadan GAMEMAPS yazmak
- Bu bir başarısızlık değil ama bilinsin: wolfdata yazarken geri
  referanssız "Carmack" yazıyor (yalnız kaçış), dosya ~2 kat büyük
  (E1-E6: ~150 KB → ~305 KB). Motor sorunsuz okuyor (iki makinede MATCH).

### 4.4 Editör: büyük Türkçe harflere işaret koymak
- **Denendi:** Harfin üst satırını silip noktaları oraya koymak.
- **Oldu:** Ö "U" gibi, İ "1" gibi, Ğ "G" gibi göründü (font yüksekliği 10,
  büyük harf tepeye kadar).
- **Sonuç:** Harfin ortasından satır atıp üst yarıyı aşağı kaydırarak üstte
  2 satır yer açılıyor (`makeRoom`); Ü/Ö noktaları harfin sol-sağ
  kenarlarına göre.

### 4.5 Editör: SplitWolf'un kendi eşyaları
- Paletteki bazı eşyalar boş kare olarak çıktı: SplitWolf'un eklediği
  eşyaların (sırt çantası vb.) spriteları VSWAP'ta değil, `lwmp\`'de.
  Editör şimdilik onları gizliyor.

### 4.6 Editör: oyun sırası
- `std::map` alfabetik sıraladığı için Spear of Destiny ilk oyun oldu;
  game.ini'deki `order` anahtarına göre sıralandı.

### 4.7 Editör: "·" karakteri
- Fontta yok ("?" çıktı); "-" kullanıldı.

---

## 5. Weltuntergang portu sırasında bulunanlar (özet)

Ayrıntı commit mesajlarında (Test 2–7) ve reverse-engineering.md'de.
- VGAGRAPH chunk 0 (resim tablosu) uzunluğu dosyada yanlış (367); 132 × 4
  bayt olarak çözülmeli.
- SplitWolf'un kendi hataları: `configname` taşması; `--goobers`/
  `--debugmode` zincirinde eksik `else`; üst üste binen çizimlerde çökme
  (Welt'te atlanıyor, `WELT_DRAW_GUARD`); birden çok oyuncuda kayıt yeni
  çalıştırmada yüklenirken ilk oyuncunun liste bağı dosyadan geliyordu →
  çökme; 64-bit'te diğer aktörler için iki bağdan biri atlanıyordu.
- SplitWolf'un döndürülmüş (8 yönlü) lwmp sanatı Kuki'nin spritelarını
  örtüyordu (roketçi asker vb.) → `welt_art.h` ile Kuki'nin sanatı önde.
