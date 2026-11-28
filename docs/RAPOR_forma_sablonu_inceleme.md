# ALFA Forma Şablonu – Vektör Denetimi ve UI/UX İncelemesi

Tarih: 2026-11-28 · Dosyalar: `Yeniden Olusturulan/Forma/Sablon/ALFA Forma Sablonu.ai / .pdf / .svg` · Üreten betik: `kaynak/forma_sablon.jsx`

## Özet

- **Vektör:** Üç dosya da tamamen vektör. Hata taramasında bulunan sorun: **0**. *(Test edildi)*
- **UI/UX (ui-ux-pro-max kuralları):**
  - Renk sistemi tutarlı ve adlandırılmış örneklerle kurulu.
  - Üç bulgu var:
    1. Lacivert bantlar gövdeden düşük kontrastla ayrılıyor; onları çizgiler belirginleştiriyor.
    2. Kare deseninin alt iki sırası neredeyse görünmüyor.
    3. Birbirine çok yakın iki açık mavi tonu kullanılıyor.
  - Logo ve yazı yerleşimi için kontrast uyarısı var: beyaz yazı/logo, desenin açık üst kısmının üzerine gelmemeli.

## 1. Vektör denetimi

| Kontrol | Sonuç |
|---|---|
| Raster, yerleştirilmiş, gömülü görüntü (.ai) | 0 / 0 / 0 |
| Mesh, eklenti, grafik, metin, sembol nesnesi | 0 |
| Yol / bileşik yol / grup | 38 / 1 (22 kare) / 1 |
| Açık yol, 3'ten az noktalı yol | 0, 0 |
| Üst üste nokta, gereksiz (doğru üzerinde) nokta | 0, 0 |
| Konturlu yol (hepsi dolgu) | 0 |
| Gizli/kilitli, fazladan nesne | 0, 0 |
| Çalışma yüzeyi dışına taşan yol | 0 |
| RGB veya gri dolgu (hepsi CMYK örnek) | 0 |
| Üzerine baskı, opaklık ≠ 100, karışım modu | 0, 0, 0 |
| 1 pt²'den küçük yol (en küçüğü 57,5 pt²) | 0 |
| Simetri sapması (tüm noktalar ve tutamaçlar) | 0,0000 pt |
| Omuz teğetliği, kol ucu açısı, yaka kalınlığı | 0° / 90° / 10,5 pt (hepsi tam) |
| Yaka ve biyenin omuz çizgisinden taşması | 0 pt |
| Kareler yan dikişte | tam hizalı (fark 0 pt) |
| PDF: görüntü, yazı tipi, metin, kontur | 0 (15 dolgu çizimi, 1 geçiş) |
| SVG: UTF-8 ve XML geçerli, `<image>`/base64, kontur, kopuk bağlantı | evet, 0, 0, 0 |
| Belge rengi | CMYK; örnekler proses, adlandırılmış |

**Küçük notlar** (hata değil):
- Örneklerdeki CMYK değerleri Illustrator'ın iç kayan nokta gösterimiyle saklanıyor (ör. 83,9999 = 84).
- Hatalı denemelerden Illustrator'da açık belgeler kaldı (adsız belgeler ve .svg kopyaları); dosyalara etkisi yok.

## 2. UI/UX incelemesi (ui-ux-pro-max)

**Kapsam:**
- Bu skill ekran arayüzleri için yazılmış. Dokunma, gezinme, form, performans ve animasyon kuralları baskı ürünü olan formaya **uygulanmaz**.
- Uygulananlar:
  - Erişilebilirlik / kontrast (`color-contrast`, `color-accessible-pairs`; ekran dışı grafik öğeler için 3:1 eşiği)
  - Görsel hiyerarşi (`visual-hierarchy`)
  - Tutarlılık (`consistency`)
  - Anlamsal renk adları (`color-semantic`)
  - Ürüne göre palet (`color-palette-from-product`)

**Ölçüm yöntemi:**
- Kontrast oranları PDF'in 600 dpi görüntüsünden ölçülen renklerle WCAG formülüne göre hesaplandı. *(Test edildi)*
- Baskıda renkler kumaşa ve baskı firmasının renk profiline göre değişir. Oranlar yön gösterir, kesin baskı sonucu değildir.

### 2.1 Renk ve kontrast ölçümleri

| Renk çifti | Oran | Değerlendirme |
|---|---|---|
| Lacivert yaka/kol bandı (#143B63) / füme gövde (#1D2536) | 1,34:1 | Düşük. Bant tek başına zor seçilir; görünürlüğü açık mavi çizgi sağlıyor. |
| Camgöbeği çizgi / lacivert bant | 4,62:1 | İyi. Bandın kenarını belirliyor. |
| Camgöbeği çizgi / gövde | 6,19:1 | İyi |
| Kare, üst sıra üstü (#408EB4) / gövde | 4,19:1 | İyi |
| Kare, 3. sıra ortası (#23587E) / gövde | 2,02:1 | Zayıf |
| Kare, 2. sıra ortası (#1A3657) / gövde | 1,25:1 | Neredeyse görünmez |
| Kare, alt sıra (#1F2A3F) / gövde | 1,01–1,12:1 | Görünmez (gövdeye karışıyor) |
| Beyaz / gövde | 15,33:1 | Çok iyi (isim, numara, logo için) |
| Beyaz / lacivert bant | 11,44:1 | Çok iyi |
| Beyaz / kare üst sırası | 3,65–4,20:1 | Sınırda (küçük yazı için yetersiz) |

### 2.2 Bulgular ve öneriler

**1. Kare deseninde alt iki sıra görünmüyor** (`visual-hierarchy`, kontrast)
- Geçiş en altta gövde rengine indiği için 2. ve 1. sıra gövdeden ayırt edilmiyor (1,0–1,25:1).
- Pratikte 4 sıranın yaklaşık 2'si görünüyor.
- Bu, 2024 fotoğrafındaki "gövdeye karışma" etkisine uyuyor; bilinçli bir seçimse sorun değil.
- **Öneri:** 4 sıranın da seçilmesi istenirse geçişin en alt rengi gövde yerine logo laciverti yapılabilir. Böylece alt sıra yaklaşık 1,3:1 olur. Ya da geçiş alt sıranın altına kadar değil, ortasına kadar uzatılabilir.

**2. Lacivert yaka ve kol bandı gövdeden zayıf ayrılıyor** (3:1 grafik öğe eşiği)
- Bant ile gövde arasında 1,34:1 var.
- Bantları ince açık mavi çizgi belirginleştiriyor (4,6:1 ve 6,2:1). Bu yüzden yapı şu haliyle çalışıyor.
- **Öneri:** çizgi kaldırılmamalı. Bantların tek başına seçilmesi istenirse daha açık bir lacivert gerekir; ancak bu logo laciverti olmaktan çıkar.

**3. Birbirine çok yakın iki açık mavi** (`consistency`)
- Yaka içi ve çizgiler için ALFA Forma Camgöbeği kullanılıyor (65/11/11/0, ekranda #46B1D2).
- Karelerin üstünde ALFA Açık Mavi kullanılıyor (58/4/1/0, ekranda #53C1ED).
- Yan yana gelince "aynı olması gereken ama tutmamış" iki ton gibi görünebilir. Baskıda da iki ayrı renk tutturmak gerekir.
- **Öneri:** çizgiler ve yaka içi de ALFA Açık Mavi olsun. Formada tek açık mavi kalır, logo rengiyle birebir aynı olur.

**4. Logo ve yazı yerleşimi için kontrast** (`color-accessible-pairs`)
- Beyaz yazı ve logo füme gövdede çok iyi okunur (15:1).
- Desenin açık üst kısmında 3,6–4,2:1'e düşüyor.
- **Öneri:**
  - Göğüs logoları, isim ve numara desenin altındaki koyu alana ya da desenin koyu alt sıralarının üzerine yerleştirilsin.
  - Açık mavi logo öğeleri gövdede iyi okunur (6,2:1).
  - Kol bandının üstünde kalan FYEV alanı gövde renginde; kontrast açısından uygun.

**5. Renk sistemi** (`color-semantic`, `consistency`) – uygun
- Her renk adlandırılmış global örnek: ALFA Füme Lacivert, ALFA Lacivert, ALFA Açık Mavi, ALFA Forma Camgöbeği ve tek bir desen geçişi.
- Ham renk değeri kullanılmıyor.
- Yaka ve kol ağzı aynı yapıda: lacivert bant ve açık mavi çizgi.

**6. Ürüne göre palet ve stil** (`color-palette-from-product`)
- Skill veritabanı spor takımı/kulüp için "takım renkleri ve enerjik vurgular" ile "blok tabanlı, canlı" stil öneriyor.
- Kare blok desen ve logo renkleri buna uyuyor.
- Veritabanının hazır paleti (kırmızı/altın) uygulanmadı: kulübün kendi renkleri önceliklidir.

**7. Baskı notu** (skill dışı genel bilgi)
- Toplam mürekkep: gövde %268, lacivert %241. Yaygın %300 sınırının altında.
- Kesin sınır baskı firmasından alınmalı.

## 3. Uygulanmayan skill kuralları

Dokunma hedefi, gezinme, formlar, performans, animasyon, duyarlı yerleşim, odak göstergesi ve ekran okuyucu: ekran arayüzüne özgü kurallar, basılı forma için geçerli değil.

## 4. Kararlar (kullanıcıyla, 2026-11-28)

| Öneri | Karar |
|---|---|
| 1. Alt sıraların kaybolması | Kaybolma etkisi istendi; "geç kaybolma" uygulandı: lacivert %30'da, üst üç sıra mavi, yalnız alt sıra gövdeye karışır |
| 2. Lacivert bantlar | Logo laciverti kalır; bantları açık mavi çizgi belirginleştirir |
| 3. İki açık mavi | Camgöbeği kaldırıldı; yaka içi ve tüm çizgiler ALFA Açık Mavi |
| 4. Logo yerleşimi | Forma v12: beyaz ALFA yazısı desenin altındaki koyu zeminde (138,6 pt); okul rozeti ve bayrak 3. sıranın (lacivert) 2. sütun karelerine ortalı |
