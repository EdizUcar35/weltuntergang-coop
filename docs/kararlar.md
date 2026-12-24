# Alınan kararlar

Her kararın yanında: kim/ne zaman (biliniyorsa), neden, elenen seçenekler.
"Kullanıcı seçti" = Ediz'in açık kararı; "Claude önerdi" = gerekçesiyle
önerilip itiraz edilmeyen tasarım kararı. **[emin değilim]** işaretli
yerlerde kaynak eksik: önceki oturumların ayrıntısı yalnız özet olarak
elimde, uydurmamak için öyle bırakıldı.

---

## 1. Proje ve repolar

### 1.1 Motor: SplitWolf
- **Karar:** Bütün iş SplitWolf üzerinde (Wolf4SDL çatalı, yerel bölünmüş
  ekran çok oyunculu). Upstream: `bitbucket.org/linuxwolf6/splitwolf`, dal
  `scrubbed_win32`, commit `00f9a97` (`splitwolf/UPSTREAM.txt`).
- **Neden:** Kullanıcı en baştan tek PC'de bölünmüş ekran oynamak
  için SplitWolf'u seçmişti; SplitWolf her oyuncunun durumunu zaten ayrı
  tutuyor (`_mp` değişkenleri), bu da internet oyununu kolaylaştırdı.
- **Elenenler:** [emin değilim] ECWolf ya da başka bir kaynak portunun
  ciddi olarak tartışıldığını hatırlamıyorum. ECWolf yalnız mod biçimi
  (pk3) bağlamında ve "şimdilik yok" diye geçti (bkz. 5.4).

### 1.2 Weltuntergang: DOS exe'sinden tersine mühendislik + `#ifdef WELT`
- **Karar:** Kuki'nin modu (2002, yalnız DOS exe'si var) exe'deki Borland
  hata ayıklama bilgisi (TDINFO) okunarak çözüldü ve her değişiklik
  SplitWolf'a yeniden yazıldı. Bütün mod kodu `#ifdef WELT` içinde,
  `VERSION_WELT` varyantı.
- **Neden:** Kaynak kodu hiç yayımlanmadı; exe sıkıştırılmamış ve
  fonksiyon adları/satır bilgisi var (bkz. reverse-engineering.md). Tek
  kaynak ağacı + tek anahtar = WELT bloklarının farkı portun tam listesi.
- **Elenenler:** DOSBox'ta orijinali oynamak (co-op yok). Ayrı bir çatal
  (bakım iki katı).

### 1.3 İki repo, biri diğerinden üretiliyor (23 Aralık 2026)
- **Karar (kullanıcı):** `wolf3d-online-coop` = düz Wolf3D/SoD co-op +
  internet; `weltuntergang-coop` = Weltuntergang co-op (internet dahil).
  Geliştirme weltuntergang-coop'ta yapılır, vanilla repo
  `tools/export-vanilla.sh` ile üretilir (unifdef -UWELT, test kancaları
  WELT_* → SW_*, "welt" kalırsa betik durur; geçici klasörde kurar, her
  kontrol geçerse hedefi değiştirir).
- **Neden:** Motor ve ağ işi bir kez yapılır, iki repoya gider.
- **Elenenler:** İki bağımsız repo (her düzeltme iki kez). [emin değilim]
  git dalları ya da submodule seçeneği konuşuldu mu bilmiyorum.
- Yerel klasör de bölündü: Wolf3D-Online-Coop, Weltuntergang-Coop, Arsiv;
  sonra (24 Aralık) tek `Wolf3D-Coop` klasöründe launcher'la birleşti
  (bkz. 4.1).

### 1.4 Repo adı ve tanıtım
- `weltuntergang-port` → `weltuntergang-coop` olarak yeniden adlandırıldı
  (eski URL yönlendiriyor; yerel klon hâlâ eski uzak adı kullanabilir).
- README İngilizce; "AI-assisted" notu, Kuki'nin freeware notu ve "Kuki
  isterse kaldırılır" notu var. Kredi: Ediz Uçar.

### 1.5 Commit yazarlığı
- **Karar (kullanıcı):** Commit'ler Ediz Uçar adına, Claude ortak yazar
  (`Co-authored-by: Claude <noreply@anthropic.com>`). Eski commit'ler
  yeniden yazılmaz (geçmişte 26 commit "Claude" adına).
- **Neden (kullanıcının sözleri):** "Kendi yazmadığım kodu üstlenemem" ama
  "tamamen ai tarafından yönetiliyor gibi duran bir profilin çok hoş
  duracağını düşünmüyorum".

### 1.6 Bölüm adları
- E*n*F*m* (E5F9 = 5. bölüm 9. kat) her yerde (commit fa9c634). Kuki'nin
  kendi kısaltması B6K9 gibiydi; İngilizce ad seçildi.

---

## 2. İnternet oyunu (netplay)

### 2.1 Deterministik lockstep
- **Karar (Claude önerdi):** Her bilgisayar oyunun tamamını çalıştırır,
  her kare yalnız girdiler gönderilir (NetCmd, 8 bayt); bir kare iki
  oyuncunun girdisi gelince işlenir. Doom ve ECWolf'un yöntemi.
- **Neden:** SplitWolf zaten bütün oyuncuları tek süreçte simüle ediyor;
  bant genişliği çok küçük (~2 KB/s); sunucu gerekmiyor.
- **Elenenler:** İstemci-sunucu durum eşitleme (Wolf4SDL'in yapısına
  büyük müdahale, çok daha fazla trafik).
- **Sonuç:** Determinizm kuralı (CLAUDE.md) ve test düzeneği (lw_nettest).

### 2.2 Bağlantı: STUN + UDP hole punching + kopyala-yapıştır kod
- **Karar (kullanıcı):** Kendi sunucumuz yok. Oyun genel STUN
  sunucusundan (stun.l.google.com:19302, stun.cloudflare.com:3478, yedek
  stun1.l.google.com) kendi genel ip:port'unu öğrenir, "kod" olarak
  gösterir; oyuncular kodu mesajla değişir, iki taraf aynı anda paket
  gönderir.
- **Elenenler:** Hamachi/ZeroTier (kullanıcı istemedi, açıkça "Hamachi
  olmadan"). Modemde port yönlendirme (kullanıcının modeminde denendi,
  bkz. denenenler.md). Relay sunucusu: CGNAT için gerekecek ama ertelendi
  (kullanıcı: "relay sunucusu bildiğim bir alan değil"). UPnP: kodu yok,
  yapılacaklarda.
- Kod **oyunun kendi UDP soketinden** alınır (bkz. denenenler.md: başka
  soketten alınan kod bayatlıyor).
- Kod değişimi konsoldan oyun penceresine taşındı (bağlantı ekranı:
  kendi kodun panoya kopyalanır, karşı kod Ctrl+V + Enter, yanlışsa
  düzeltilebilir). Açık NAT'ta host'a kodsuz ulaşılabiliyor.

### 2.3 Sabit iç düzen, yalnız yerel görüntü
- **Karar:** İnternet oyununda her iki makine 2 oyunculu 2x1 düzende
  1280x400 iç çözünürlükle çizer; pencere yalnız yerel oyuncuyu gösterir
  (`lwNetView`, test için `--netview N`).
- **Neden:** Oyun mantığı görüntüye bağlı (GunAttack `visflags`, GetBonus
  çizimde çalışıyor); farklı çözünürlükte oyun ayrışıyordu.
- **Elenen:** Görüntüden bağımsızlaştırmak için motoru değiştirmek (çok
  dokunuş, Wolf4SDL davranışını bozma riski).

### 2.4 70 Hz, bir tic = bir kare
- Orijinal oyun gibi 70 kare/s. Görüntü 4:3, önce tam sayı en-yakın sonra
  yumuşak ölçek ("sharp bilinear"); `--noaspect` 16:10.
- İnternet oyununda **vsync yok** (70 Hz'i 60 Hz ekrana zorlamak iki
  tarafı da takılttı).
- Fare: SDL göreli fare modu (pencere ortasına ışınlama yerine).

### 2.5 Giriş gecikmesi: başta ölçüm, oyunda kendini ayarlar (protokol 5)
- **Karar (kullanıcı: "adaptif gecikme ve gerekirse resync"):** Host 10
  ping ölçer, başlangıç gecikmesi (rtt/2 + 12 ms) kareye yuvarlanır +1,
  2..12 kare. Oyun sırasında **her taraf kendi gecikmesini** ayarlar:
  karşı taraf son saniyede ≥3 kez beklediyse +1 (bu değer 1 dakika taban
  olur) ya da rtt daha fazlasını istiyorsa +1; 10 sessiz saniyeden sonra,
  rtt + 12 ms payı sığıyorsa ve taban izin veriyorsa −1.
- **Neden:** Gecikme tek taraflı olabilir: her girdi hangi kareye ait
  olduğunu taşır; büyüyen gecikme bir girdiyi tekrarlar, küçülen birini
  atar. İki tarafın anlaşması gerekmiyor.
- **Elenen:** Simetrik/anlaşmalı gecikme değişimi (ek protokol, ek
  bekleme). Basit "rtt'ye göre aşağı-yukarı" ilk sürüm salındı (bkz.
  denenenler.md), taban + pay eklendi.
- `--netdelay N` gecikmeyi sabitler, ayarı kapatır.

### 2.6 Desync olunca oturum bitmez: resync
- **Karar (kullanıcı istedi: "otomatik senkron düzeltme"):** Her 35 karede
  durum hash'i karşılaştırılır; fark görülünce girdiye resync biti
  konur, iki oyun aynı karede durur, host'un kaydı (`net-resync.sav`) 1 KB
  parçalarla karşıya gider, ikisi de yükler. Dakikada 4 resync oturumu
  bitirir (net-log.txt istenir).
- **Elenen:** Desync'te oturumu bitirmek (ilk test sürümü öyleydi).

### 2.7 Aynı exe ve aynı veri şartı
- HELLO paketinde protokol, `BuildId` (derleme tarih/saati + varyant) ve
  veri hash'i (maphead, gamemaps, vswap) var; farklıysa bağlantı
  reddedilir ("arkadaşının başka sürümü / başka dosyaları var").
- Sonuç: arkadaşlara her zaman aynı paketin (zip) gitmesi gerekiyor.

### 2.8 Şimdilik 2 oyuncu
- İnternet oyunu 2 kişilik. 3-4 kişi online sonraki iş (yapılacaklar).

---

## 3. Co-op kuralları (iki repo)

Kullanıcının seçimleri (24 Aralık, soru kartlarıyla):

| Konu | Seçim | Elenen / not |
|---|---|---|
| Canlar bitince | **Bölüm ikisi için de baştan başlar**; takımın tek can sayacı (3), 1UP'lar ekler | sonsuz can (SplitWolf), kişi başı oyun sonu |
| Anahtarlar | **Ortak**, ölünce kaybolmaz | kişisel anahtar |
| Kayıt | **İki oyuncu da** pause menüsünden kaydedebilir; yüklemeyi host seçer | yalnız host |
| Denge profili | **Dengeli (önerilen)** varsayılan | Klasik, Hafif, Zor seçilebilir |
| Kalıcı eşya | **Sadece silahlar kalıcı** (makineli, chaingun, Welt tüfeği) | her şey kalıcı / hiçbiri |
| Takım çıkışı | **Evet, yaşayan herkes yakında olmalı** (5 kare, Chebyshev) | ilk basan bitirir |
| Klasör | **Tek klasör, içinde launcher** | ayrı klasörler |

- Neden: kullanıcı 2 kişide co-op'u fazla kolay buldu (bosslar, koşarak
  geçilen bölümler, chaingun bulmak zor).
- Profiller (fazladan oyuncu başına): düşman canı +0/+25/+50/+100 %, boss
  +75/+100/+150/+200 %, düşen mermi +0/+25/+50/+100 %, bekleyen düşman
  kopyası %100/115/130/150 (Klasik/Hafif/Dengeli/Zor). Ek kopyanın hangi
  düşmana düşeceği harita noktasının hash'inden (her PC'de aynı).
- Silah kalır: statik nesnenin bayraklarında oyuncu başına bit
  (`FL_STAT_TAKEN(p) = 0x01000000u << p`), kayıtla korunur. 24 Aralık
  düzeltmesi: bit yalnız oyuncu o silaha **hâlâ sahipse** engeller (ölen
  oyuncu tekrar alabilir).
- Weltuntergang kendi kuralını korur: kişi başı 3 can, biten oyun biter.
- Hasar/eşya flaşları internet oyununda yalnız kendi oyuncunda.

---

## 4. Launcher

### 4.1 Tek pencere, game.ini'li klasörler
- **Karar:** Win32, bağımlılıksız C (`tools/launcher/launcher.c`), tek
  pencere; `games\<klasör>\game.ini` olan her oyun listelenir, görev
  paketleri kendi başlığı altında, `mods\` altındaki veri modları "Modlar"
  altında. Türkçe/İngilizce.
- **Neden:** Kullanıcı tek klasör + launcher istedi; .bat dosyaları zordu.
- **Elenenler:** [emin değilim] kullanıcının fikir listesinde "birleşik
  menü" (oyun içi) vardı; launcher seçildi, oyun içi menü yapılmadı.
- Oyunu konsolsuz başlatır (`CREATE_NO_WINDOW`), hataları oyunun
  `last-error.txt`'sinden ve çıkış kodundan gösterir.
- İkon: launcher'ın yanına `icon.ico` konursa o kullanılır.

### 4.2 Sadeleştirme (24 Aralık, kullanıcı: "launcher biraz daha basitleştirilebilir")
- "Devam et" (son oyunun en yeni kaydı, yoksa son ayarlarla), üç büyük mod
  düğmesi (Bu bilgisayarda / İnternette host / Arkadaşıma katıl), ayrıntılar
  "Ayrıntılı ayarlar" altında katlı.
- Bölünmüş ekran kayıtları listede ve **kayıttaki oyuncu sayısı/düzeniyle**
  açılır (kayıt düzene bağlı, bkz. teknik-notlar).
- "Mod ekle…", "Harita ekle…" (wolfmod.exe), "Harita editörü"
  (splitwolf-editor.exe) yalnız araçlar varsa görünür.

### 4.3 Bölünmüş ekran ayrıntıları (kullanıcı seçimleri, 24 Aralık)
- 3 oyuncuda boş 4. çeyrek: **büyük ortak harita** (önerilen). [emin
  değilim] diğer seçeneklerin tam metni kayıtlı değil.
- Köşe haritası: **Tab ile küçük → büyük → kapalı** (önerilen), oyuncu
  başına. Gamepad'de Back.
- Haritadaki oyuncu işaretleri oyuncunun kendi rengiyle.
- 4 oyunculu düzende durum çubukları tam boy.

---

## 5. Mod ve harita

### 5.1 Otomatik uyarlama katmanları (kullanıcı: "hangi mod yüklenirse launcher bizim sürümle uyumlu hale getirsin")
- **Claude'un cevabı ve karar:** Rastgele kod modları otomatik
  çevrilemez. Katmanlar:
  1. Yalnız veri değişmiş modlar: tam otomatik (**yapıldı**).
  2. Veri + basit exe tabloları (grafik/ses düzeni çalışma anında, exe'den
     tablo çıkarıp mod.ini'ye yazmak): **planlandı, yapılmadı**.
  3. Kod değişikliği: yalnız rapor (**yapıldı**: EXE "orijinal"de saklanır,
     raporda söylenir).
- ECWolf/GZDoom pk3/wad: desteklenmiyor (rapor söyler).

### 5.2 Parça parça kontrol, eksik parça ana oyundan
- **Karar (Claude):** wolfmod her parçayı ana oyunla karşılaştırır ve
  motorun kullanabildiğini alır; uymayan parça ana oyununkiyle kalır:
  haritaların boş yerleri ana oyunla dolar (sonraki bölümde çökmesin
  diye), 64x64 olmayan harita değiştirilir; VGAGRAPH/AUDIO parça sayısı
  tutmazsa orijinal kalır; sprite sayısı farklıysa sıra kontrolü yapılır.
- **Neden:** Kısmen çalışan mod hiç çalışmayandan iyi; motor parça
  sayılarını derlemede sabitliyor (gfxv_wl6.h, audiowl6.h).
- Mod ekleme **hiçbir şey silmez/üzerine yazmaz**: her mod yeni klasör
  (`ad 2`, `ad 3`...), klasör adı ASCII'ye çevrilir, görünen ad mod.ini'de.

### 5.3 Tek harita: "Haritalarım" koleksiyonu
- **Karar (Claude, kullanıcı "tek bir harita ekleme kolaylığı" istedi):**
  `mods\Haritalarim-<Oyun>\` bir mod gibi; başta ana oyunun haritalarının
  kopyası; eklenen harita sıradaki **normal** bölüm yerine girer (Wolf3D:
  her bölümün 1-8. haritaları; SoD: 1-4, 6-9, 11-15, 17 → boss ve gizli
  bölümler hariç). Harita bitince oyun ana oyunun sıradaki haritasıyla
  devam eder.
- **Elenenler:** Ana oyunun haritasını değiştirmek (asla), her harita için
  ayrı mod klasörü (liste kalabalığı), boss/gizli yerlere koymak (bölüm
  sonu farklı çalışıyor).
- Çok harita (8'den fazla yeni) ya da kendi VSWAP'ıyla gelen harita →
  otomatik olarak mod olarak eklenir.

### 5.4 mod.ini UTF-16LE
- Launcher `GetPrivateProfileStringW` ile okuyor; ANSI dosyada Türkçe ad
  (Haritalarım) bozuluyor, UTF-16LE BOM'lu dosyada her dil doğru.

### 5.5 Harita editörü: oyunun görünümünde ayrı program
- **Karar (kullanıcı seçti: "Oyunun görünümünde ayrı program (önerilen)"):**
  SDL programı, oyunun paleti/fontu/duvarları/spriteları, 3D önizleme,
  co-op kontrolü, test düğmesi; launcher'dan açılır; burada başlıksız test
  edilebilir (`--selftest`). [emin değilim] diğer seçeneklerin tam
  metni kayıtlı değil (launcher içine Win32 editör gibi bir seçenek
  vardı sanırım).
- Tek başlangıç yeterli kabul edildi; 2-4 için ayrı başlangıç nesnesi
  eklenmedi: motor diğerlerini başlangıcın yanına koyuyor, editör o yeri
  gösteriyor.
- Orijinal oyun haritaları salt okunur; değişiklik koleksiyona kaydedilir.
  Mod haritası kaydedilince eski dosyalar bir kez `.yedek` olarak saklanır.
- Türkçe harfler oyunun fontunda yok: editör kendi çiziyor (büyük
  harflerde orta satırı atıp üste işaret koyarak).

---

## 6. Motor düzeltmeleri (davranış kararları)

- **MAXACTORS 250 → 1000** ve düşman kopyaları sınırın 100 altında durur:
  3-4 kişide büyük bölümler çökertiyordu. Kopya kesme kararı haritadan
  belirlendiği için her PC'de aynı (determinizm korunuyor).
- **2-4. oyuncu aynı odada doğar:** SpawnPlayer önce başlangıçtan
  yürünerek (kapılar açık, 4 kare içinde) ulaşılan boş kareyi arar, yoksa
  eski kural. SoD Tunnels 2/3'te duvar arkasında doğuyorlardı.
- **`--split 4`** izinli (SplitWolf bir eksik sayıyordu).
- Yanlış komut satırı seçeneği görünür hata verir (mesaj kutusu +
  last-error.txt), konsola gizlice yazılmaz.
- SplitWolf'un rastgele tank/MG42'si: süre yerine paylaşılan tohumla
  (`lwSpawnSeed`); Weltuntergang'da tamamen kapalı (Kuki'nin modunda yok).
- Weltuntergang'da Kuki'nin sanatı SplitWolf'un lwmp sanatının önünde
  (`welt_art.h`).

---

## 7. Ertelenen kararlar (kullanıcı: "bekleyebilir")

- Relay sunucusu (CGNAT için): kullanıcı alanı bilmiyor, sonra.
- Weltuntergang motosiklet bölümleri (E5F9/E6F9): ayrı zaman ayıracak.
- HD (1. aşama: yüksek iç çözünürlük), serbest kullanımlı HD sanat
  bulunursa bağlantı.
- GitHub Release (veri içermeyen hazır zip).
- Mod uyumluluk 2. katman.
