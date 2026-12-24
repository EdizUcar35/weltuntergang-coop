# Yapılacaklar: bilinen buglar, doğrulanmamışlar, sıradaki işler

Durum tarihi: 24 Aralık 2026 akşamı. Sıra = önerilen öncelik.
`docs/TODO.md` (İngilizce, eski) bu listeyle değiştirildi.

---

## A. Önce doğrulanması gerekenler (Windows'ta elle deneme sonucu yok)

Bunlar derlendi, bilgisayara kondu, mantıkları Linux'ta test edildi, ama
Windows'ta elle denendiğine dair **kayıtlı sonuç yok**. Kullanıcı deneyip sonuç/ekran
görüntüsü gönderecek; gelen hatalar her şeyden önce gelir. (Penceresiz
denenenler, 24 Aralık: `wolfmod info`, `import`, `addmap`; editörün
`--selftest`'i; ikisi de Windows'ta geçti.)

1. **Yeni launcher** (`Wolf3D-Coop.exe`): açılıyor mu, düzen doğru mu
   (pencere boyu satırlara göre değişiyor), "Devam et", üç mod düğmesi,
   oyun/mod açılır listeleri, "Ayrıntılı ayarlar", dil değişimi, bölünmüş
   ekran kaydını kayıttaki oyuncu sayısıyla açma, oyun kapanınca geri
   gelme, hata mesajı.
2. **wolfmod.exe**: "Mod ekle…" ve "Harita ekle…" dosya seçme, rapor
   kutusu, `@select` ile seçim, Türkçe karakterli yollar, UTF-16 mod.ini'nin
   launcher'da doğru görünmesi ("Haritalarım").
3. **splitwolf-editor.exe**: açılış (kök klasörü bulma), pencere ölçeği,
   fare, Türkçe metin, 3D görünümde fare yakalama ve Esc, Test (F5) ile
   oyunu açıp kapanınca editöre dönme, Farklı kaydet.
4. **Oyun exe'leri (24 Aralık sonu derlemeleri)**: bölünmüş ekranda 3-4
   kişi (büyük bölüm, ör. E4M8 zor), aynı odada doğma, köşe haritası
   boyları, Tab/Back döngüsü.

## B. İnternet ve oynanış testleri (kullanıcı + arkadaşlar)

5. **Protokol 5 ile gerçek internet testi**: uyarlanan gecikme,
   net-log.txt'deki "delay A -> B" satırları, resync. Herkes aynı zip'i
   kullanmalı (BuildId).
6. **Zorluk profillerinin değerlendirilmesi** 3-4 kişide (kullanıcının
   kararıydı, oynanarak yapılacak). Gerekirse sayılar (lw_coop.cpp)
   ayarlanır.
7. Eski derlemelerle yapılmış kayıtların yüklenmesi (test edilmedi).

## C. Bilinen buglar ve sınırlar

- **İnternet kaydı bölünmüş ekranda açılmıyor** (ve tersi düzen farkında):
  SplitWolf kayda görüntü düzenini yazıyor → "GetNewActor: No free spots".
  Şimdilik ayrı kayıt türleri; asıl düzeltme: yüklerken kayıttaki düzen
  verisini mevcut düzene uyarlamak (LWMP_LoadTheGame) [yapılabilirliği
  incelenmedi].
- Launcher'da Esc launcher'ı kapatır (IsDialogMessage → IDCANCEL);
  istenmeyen olabilir [kullanıcıda denenmedi].
- Koleksiyonun mod.ini'sindeki görünen ad son yazanın diline göre
  ("Haritalarım" / "My maps").
- wolfmod: sprite'ları yeniden çizilmiş modlarda araya ekleme
  anlaşılamıyor (yalnız uyarı). VGAGRAPH/AUDIO sayısı farklıysa o parça
  tamamen orijinal kalıyor.
- wolfmod `SaveMaps` sıkıştırmasız Carmack yazıyor (dosya ~2 kat).
- **[araştırılacak]** VSWAP yeniden yazılınca bayt bayt aynı çıkmıyor: WL6'da
  112 bayt kısa (1.544.376 → 1.544.264), SoD'da 94 bayt kısa (1.616.544 →
  1.616.450), Weltuntergang'da boyut aynı ama içerik farklı. Bütün sayfaların
  içeriği aynı (`v` programı: diff 0), oyun dosyayı açıyor. Muhtemel neden
  orijinaldeki hizalama boşlukları (doğrulanmadı; ayrıca bkz.
  teknik-notlar.md §1.2, dolgu ve sayfa boyutu). Deneme:
  `build/test-tools/v.exe VSWAP.WL6`.
- Editör: SplitWolf'un lwmp'deki eşyaları (sırt çantası vb.) palette
  yok; 24/58/49 kodlarının SplitWolf modlarındaki özel davranışı
  incelenmedi.
- Editör SoD boss/gizli bölüm yerleri listeden (4, 9, 15, 17, 20 / 18, 19)
  oyunda doğrulanmadı.
- İnternet oyununda "game over" sonrası oturum yönetimi (NETPLAY adım 6:
  aynı exe/veri/seçenek kontrolü var, ama oyun sonunda lobiye dönüş yok).
- Hole punching CGNAT/simetrik NAT arkasında çalışmaz (relay yok).

## D. Sıradaki işler (kararlaştırılmış)

8. **3-4 oyuncu internet** (şu an yalnız 2). NetCmd/ring/hash yapısı
   oyuncu sayısından bağımsız tasarlanmadı [ne kadar değişiklik
   gerektiği incelenmedi]; bölünmüş ekran 4 kişiyi zaten taşıyor.
9. **Mod uyumluluğu 2. katman** (kullanıcı modları söylerse oradan):
   - grafik/ses düzenini çalışma anında veriden okumak (VGAGRAPH parça
     sayısı farklı modlar),
   - modun EXE'sinden tablo çıkarıp mod.ini'ye yazmak (statinfo, düşman
     canları vb.; Weltuntergang için yazılan araçlar: tdinfo.py, disasm.py,
     compare_src.py, kuki_states.py — ama çoğu modda TDINFO yok),
   - sprite sırasını şekle göre eşleştirmek.
10. **Editör eklemeleri**: alan seçme/kopyalama/yapıştırma, kenarı
    otomatik duvarla kapatma, birden çok harita yerini taşıma; kullanıcı
    geri bildirimine göre.
11. **UPnP** port açma (miniupnpc) — NETPLAY adım 7'de "todo".
12. **Relay sunucusu** (CGNAT için) — ertelendi, kullanıcı alanı bilmiyor;
    yapılacaksa ucuz/bedava VPS + küçük UDP aktarıcı.
13. **Weltuntergang motosiklet bölümleri** (E5F9/E6F9): Kuki'nin
    `ControlMovement`, `ClipMove`, `TryMove`, `VictoryTile` değişiklikleri
    (MODDING.md §9). Ayrıca Kuki'nin ara ekran/zafer metinleri.
14. **HD 1. aşama** (yüksek iç çözünürlük); serbest kullanımlı HD sanat
    bulunursa bağlantı.
15. **GitHub Release**: veri içermeyen hazır zip (launcher + exe'ler +
    lwmp + DLL'ler) iki repo için.
16. **Hatırlatma (kullanıcıya):** GitHub hesabında iki adımlı doğrulama
    (2FA) **20 Ocak 2027'den önce** açılmalı.

## E. Her teslimde yapılacaklar (kontrol listesi)

- [ ] Değişen varyantları derle (4 oyun + launcher + wolfmod + editör).
- [ ] Test (CLAUDE.md "Test"): net-pair MATCH (WL6, SoD), ilgili ekran görüntüsü,
      editör `--selftest`, wolfmod örnek import.
- [ ] Kullanıcının `Wolf3D-Coop\` klasörüne kopyala; exe'lerin .pdb'lerini
      `Arsiv\gelistirme\pdb\<tarih>\` altına koy.
- [ ] Arkadaş zip'i: **kopyalamadan sonra** `tools/make-package.sh` (exe'leri
      oyun klasöründen alır), sonra eski zip'in yerine koy.
- [ ] Belgeler: bu dosya, NETPLAY.md, OKU-BENI.txt, HARITA-REHBERI.txt.
- [ ] Commit (Ediz Uçar + Co-authored-by Claude); export-vanilla, vanilla
      commit.
- [ ] Push: yalnız derleme ve testler geçtikten sonra, ayrı adımda,
      kullanıcının onayıyla (iki repo).
- [ ] Ağ protokolü değiştiyse kullanıcıya: arkadaşlar yeni zip'i kullanmalı.
