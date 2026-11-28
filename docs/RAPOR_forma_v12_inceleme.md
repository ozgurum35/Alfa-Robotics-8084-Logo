# ALFA 8084 Forma v12 – Vektör, Simetri ve UI/UX İncelemesi

Tarih: 2026-11-28 (son hal: arka sponsorlar satır düzeninde, commit `b5ccbad`) · Dosyalar: `Yeniden Olusturulan/Forma/ALFA 8084 - Forma v12.ai / .pdf / .svg` · Üreten betik: `kaynak/forma_v12.jsx` (şablon: `kaynak/forma_sablon.jsx`)

## Özet

- **Işıma ve efektler vektör mü?** Evet, hepsi Illustrator'da vektör yol olarak çizili. *(Test edildi)*
  - **Derinlik** (ön logo ve arka amblem): 36 kaydırılmış kopyanın birleşimi, tek lacivert yol.
  - **Işıma** (ön logo ve arka amblem): silüetin 24 kademeli dış ofseti, her kat %4 opaklık.
  - **Kare ışıması:** 12 kat, %8 opaklık, desen geçişi renginde.
  - **Arka ayırıcı çizgi:** tek dolgulu yol (4 nokta); efekt ve saydamlık yok.
  - Canlı efekt, raster, bulanıklaştırma, eklenti nesnesi yok.
  - Tek özel durum saydamlık: 60 saydam nesne (48 × %4, 12 × %8), içlerinde 264 yol. Baskıcıya bildirilmeli; PDF/X-4 canlı saydamlığı korur.
- **Simetri:** Hata yok. *(Test edildi)*
- **Vektör hataları:** 0. *(Test edildi)*
- **UI/UX:** Hiyerarşi ve hizalama doğru. Arka için üç öneri var (bölüm 5); önde yeni değişiklik önermiyorum (bölüm 4).

## 1. Simetri denetimi

Ön eksen x = 237,745; arka eksen x = 604,145 (gövde sınırlarından).

**Ön ve kollar**

| Öğe | Eksene göre merkez (pt) | Boyut (pt) | Sonuç |
|---|---|---|---|
| Okul rozeti / Türk bayrağı | −49,340 / +49,340; aynı y | 39,95 × 39,95 (ikisi de) | Tam simetrik |
| ALFA yazı logosu | 0,000 | 138,60 × 71,05 | Tam ortalı |
| Derinlik + ışıma grubu | 0,000 | 150,60 × 83,05 | Ortalı (derinlik bilinçli olarak sağ alta düşer) |
| FIRST / FYEV (kollar) | Kol orta çizgisinde ±120,09; aynı y; ±26,234° | 30 / 44 pt yükseklik | Ayna konumda. Logoların şekli farklı olduğundan sınır kutuları farklı. |
| Ön / arka gövde | aynı üst ve alt kenar | en 322,45, boy 331,00 | Aynı |

**Arka**

| Öğe | Eksene göre merkez (pt) | Boyut (pt) | Sonuç |
|---|---|---|---|
| "ÜMRANİYE ATATÜRK MTAL" | 0,000 | 111,0 × 8,16 | Tam ortalı |
| ALFA amblemi | Kalkan ekseni 0,0000 | 91,96 × 97,00 | Kalkan ekseni ortalı. Kutu merkezi 2,513 sağda; bu bilinçli (kurt kulağı sağa taşıyor). |
| İstanbul Ticaret Borsası | 0,0000 | 125,0 × 23,9 | Tam ortalı |
| Sol sütun: Boeing, Ümraniye Bld. | −39,9945 (ikisi de) | 65,5 × 15,0 / 50,1 × 22,0 | Alt alta ortalı |
| Sağ sütun: Rockwell, Çetinkaya | +39,9945 (ikisi de) | 65,0 × 15,0 / 64,6 × 13,0 | Alt alta ortalı; sütunlar simetrik |
| Yan yana satırlar | Satır merkezleri −291,36 ve −318,86 (iki logo da aynı) | – | Yan yana ortalı |
| Ayırıcı çizgi | 0,0000 | 0,45 × 52,0 | Tam eksende |

Sponsor grubunun sınır kutusu eksenden 0,146 pt sola kayık görünür. Bu hata değil: Boeing (65,5) Rockwell'den (65,0) 0,5 pt geniş, sütunlar ise merkezden simetrik.

## 2. Vektör denetimi

| Kontrol | Sonuç |
|---|---|
| Raster, yerleştirilmiş, gömülü, mesh, eklenti, grafik, metin, sembol | 0 |
| Yol / bileşik yol / grup | 1282 / 154 / 90 |
| Açık yol, 3'ten az noktalı yol, üst üste nokta | 0, 0, 0 |
| 0,01 pt²'den küçük yol | 0 (en küçüğü 0,021 pt²) |
| Konturlu, gizli, RGB/gri dolgu, üzerine baskı, karışım modu | 0 |
| Çalışma yüzeyi dışına taşan yol | 0 |
| PDF: görüntü / yazı tipi | 0 / 0 |
| SVG: UTF-8 ve XML geçerli, `<image>` | evet, 0 |
| Belge rengi | CMYK; renkler adlandırılmış örnekler (sponsorların kendi renkleri hariç) |

- Şekli değiştirmeyen temizlik (`tidy()`) her üretimde çalışır. Sponsorlarda küçültmeden sonra da çalışır; küçültme iki noktayı 0,001 pt'den yakına getirebiliyordu.
- **1 pt²'den küçük 88 yol** gerçek ayrıntıdır: okul rozeti harfleri (50), ışıma ve derinlikteki harf içi boşluklar (15), sponsor logolarının küçük harf parçaları (14), FIRST ve FYEV ayrıntıları (9). Çizim gerçek boyutun yaklaşık 7,5'te biri; baskıda büyürler.

## 3. UI/UX incelemesi (ui-ux-pro-max)

**Kapsam:** Dokunma, gezinme, form, animasyon ve performans kuralları ekran arayüzüne özgüdür; basılı formaya uygulanmaz. Uygulananlar: `color-contrast` ve `color-accessible-pairs` (grafik öğe için 3:1), `visual-hierarchy`, `whitespace-balance`, `consistency`, `color-semantic`, ürün/stil verisi (Sports Team, Dark Mode).

**Ölçüm:** Renkler son PDF'in 600 dpi görüntüsünden alındı; oranlar WCAG formülüyle hesaplandı. Baskıda renkler kumaşa göre değişir; oranlar yön gösterir. *(Test edildi)*

### 3.1 Kontrast

| Renk çifti | Oran | Değerlendirme |
|---|---|---|
| Beyaz logolar ve yazılar / gövde (#1E2636) | 15,15:1 | Çok iyi |
| İTB simgesindeki açık mavi / gövde | 6,19:1 | İyi |
| Arka ayırıcı çizgi (ortası) / gövde | 7,46:1 | İyi; uçlarda çizgi sivrildiği için doğal olarak azalır |
| Beyaz logo / ön ışımanın en yoğun yeri | 4,01:1 | İyi (büyük grafik ≥ 3:1) |
| Okul rozeti açık mavisi / 3. sıra karesi | 4,89:1 | İyi |
| Bayrak kırmızısı / 3. sıra karesi | 2,31:1 | Zayıf; kenar eklenmemesi kullanıcı kararı |

### 3.2 Bulgular

1. **Görsel hiyerarşi (`visual-hierarchy`) – uygun.**
   - Ön: tek odak ALFA logosu; rozet ve bayrak ikinci, kol logoları üçüncü düzey.
   - Arka: okul adı → amblem (en büyük, tek efektli öğe) → İTB (125 pt) → yan yana sponsorlar (65 pt sütunlar). Boyutlar düzenli küçülüyor; sponsorların hiçbiri amblemle yarışmıyor.
2. **Hizalama ve tutarlılık (`consistency`) – uygun, bir küçük nokta.**
   - Arka bir ızgaraya oturuyor: tek eksen, iki simetrik sütun, eşit satır aralıkları (9 pt), eşit çizgi mesafesi.
   - Sponsorların dördü tek renk beyaz; İTB ise beyaz + açık mavi. Bu açık mavi (#45B2D4) ALFA Açık Mavi'ye (#55C2EE) çok yakın ama aynı değil. Şablon raporunda kaldırılan "birbirine çok yakın iki açık mavi" durumu arkada küçük ölçekte yeniden oluşuyor. Öneri A'ya bakın.
3. **Boşluk dengesi (`whitespace-balance`) – zayıf nokta.**
   - Arkada içerik −330 pt'de bitiyor; etek −422 pt. Alttaki ~92 pt (gerçekte ~25 cm) boş koyu alan, üstteki dolu kısımla dengesiz; arka "üstten ağır" duruyor. Öneri B'ye bakın.
4. **Efekt kullanımı – uygun.** Skill'in Dark Mode stili ışımayı "az ve seçici" önerir. Formada ışıma yalnız iki odakta (ön logo, arka amblem) ve karelerde hafifçe var; sponsorlara ve ayırıcıya efekt verilmedi. FIRST, FYEV ve Ümraniye Bld. kılavuzları efekti yasaklıyor.
5. **Anlamsal renk adları (`color-semantic`) – uygun.** Formanın kendi renkleri adlandırılmış örnek. İTB'nin açık mavisi ve FIRST'ün Cool Gray'i logoların kendi renkleri; dokunulmadı.

## 4. Ön düzen önerileri

**Önerim: önde değişiklik yapılmasın.**
- Rozet, bayrak, logo ve desen birlikte okunuyor; simetri tam.
- Sponsorlar arkaya taşındığı için logonun altındaki ~140 pt boş alan artık sponsor için ayrılmış değil. Boş kalması, ön yüzün tek odağını (ALFA logosu) güçlendiriyor. Buraya bir öğe eklenmesini önermiyorum.
- Daha önce önerilen bayrak kenarı kullanıcı kararıyla eklenmedi.
- Açık konu önde değil kolda: FIRST kılavuzu logonun döndürülmemesini istiyor, formada kola paralel olsun diye 26,2° döndürülü. Baskıdan önce karar verilmeli.

## 5. Arka düzen önerileri

**Öneri A (önerim): İTB logosu da tek renk beyaz olsun.**
- Beş sponsor aynı dilde olur; arkada beyaz dışında tek renk ALFA'nın kendi açık mavisi kalır (amblem, ışıma, ayırıcı).
- Yakın ama farklı iki açık mavi sorunu ortadan kalkar.
- Kurumların logolarının koyu zeminde tek renk beyaz kullanımı yaygın kabul görür; yine de İTB'den onay alınmalı. Elimizdeki iki renkli sürüm de resmî dosya değil, 2026 formasından.

**Öneri B: Alttaki boşluk için karar.**
- İsim/numara gelecekse alan onlar için uygun; olduğu gibi kalsın.
- Gelmeyecekse: İTB yerinde kalsın (kullanıcı onu yukarı aldırdı), satır aralıkları 9 → 14 pt ve İTB ile çiftler arası biraz açılsın. Böylece blok aşağı doğru yayılır, alt boşluk ~70 pt'ye iner ve sponsorlar daha rahat okunur.

**Öneri C (düşük öncelik): Ayırıcı çizginin uzaktan görünürlüğü.**
- Ortası 0,45 pt, gerçekte ~1,2 mm. Yakından zarif, ancak 3–5 m'den neredeyse görünmez olur. Bu bilinçli bir "zarif" seçim; görünür olması istenirse 0,6–0,7 pt yeterli.

## 6. Uygulanmayan skill kuralları

Dokunma hedefi, gezinme, formlar, animasyon, performans, duyarlı yerleşim, odak göstergesi ve ekran okuyucu: ekran arayüzüne özgü; basılı forma için geçerli değil.

## 7. Kararlar (kullanıcıyla, 2026-11-28)

| Konu | Karar |
|---|---|
| Bayrağa kenar | Eklenmeyecek (kenar kontrastı 2,31:1 bilinerek) |
| Arka sponsorlar | Beyaz sürümler; İTB üstte büyük, altında Boeing \| Rockwell ve Ümraniye Bld. \| Çetinkaya; tek ince ayırıcı; alt alta ve yan yana ortalı. Renkli sürümler, beyaz panel, etek bloğu ve renk geçişi denendi, seçilmedi. |
| Üretim yöntemi | Forma her değişiklikte betikle baştan üretilir |
