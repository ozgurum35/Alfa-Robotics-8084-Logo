# ALFA 8084 Forma v12 – Vektör, Simetri ve UI/UX İncelemesi

Tarih: 2026-11-28 · Dosyalar: `Yeniden Olusturulan/Forma/ALFA 8084 - Forma v12.ai / .pdf / .svg` · Üreten betik: `kaynak/forma_v12.jsx` (şablon: `kaynak/forma_sablon.jsx`)

## Özet

- **Işıma ve efektler vektör mü?** Evet, hepsi vektör.
  - **Derinlik:** ALFA logosunun 36 kaydırılmış kopyasının birleşimi, tek lacivert yol.
  - **Işıma:** Logo silüetinin 24 kademeli dış ofseti; her kat %4 opaklıkta.
  - **Kare ışıması:** 12 kat, %8 opaklık, desen geçişi renginde.
  - Canlı efekt, raster ve bulanıklaştırma yok. *(Test edildi: raster/eklenti/mesh 0, PDF'te görüntü 0)*
  - Tek özel durum saydamlık: 36 nesne %4 veya %8 opaklıkta. Baskıcıya "PDF saydamlık içeriyor" diye belirtilmeli; PDF/X-4 ile canlı saydamlık korunur.
- **Simetri:** Hata yok. *(Test edildi)*
- **Vektör hataları:** İlk denetimde şekli değiştirmeyen kusurlar bulundu ve 38 düzeltmeyle giderildi. Şimdi 0. *(Test edildi)*
- **UI/UX:** Hiyerarşi ve renk sistemi doğru kurulu. Bir zayıf nokta var: bayrağın kırmızısı lacivert kare zeminden düşük parlaklık kontrastıyla ayrılıyor (2,31:1). Öneri 1'e bakın.

## 1. Simetri denetimi

| Öğe | Eksene göre merkez (pt) | Boyut (pt) | Sonuç |
|---|---|---|---|
| Okul rozeti / Türk bayrağı | −49,340 / +49,340; aynı y (376,338) | 39,95 × 39,95 (ikisi de) | Tam simetrik |
| ALFA yazı logosu | 0,000 | 138,60 × 71,05 | Tam ortalı |
| Derinlik + ışıma grubu | 0,000 (ışıma iki yana 6 pt) | 150,60 × 83,05 | Ortalı. Derinlik bilinçli olarak sağ alta düşer (ışık sol üstten). |
| FIRST / FYEV (kollar) | Kol orta çizgisinde ±120,09; aynı y (−212,54); ±26,234° | 30 / 44 pt yükseklik | Ayna konumda. Logoların şekli farklı olduğundan sınır kutuları farklı. |
| Ön / arka gövde | aynı üst ve alt kenar | en 322,45 (kollarla), boy 331,00 | Aynı |
| Şablon (yaka, biye, kol, desen) | Simetri sapması 0,0000 pt (38 yol, 546 nokta) | – | Tam |

## 2. Vektör denetimi

| Kontrol | İlk denetim | Düzeltme sonrası |
|---|---|---|
| Raster, yerleştirilmiş, gömülü, mesh, eklenti, metin, sembol | 0 | 0 |
| Açık yol (kırpma hariç) | 24 | **0** |
| 3'ten az noktalı yol (boş nokta) | 2 | **0** |
| Üst üste nokta | 37 | **0** |
| 0,01 pt²'den küçük yol | 3 | **0** |
| Konturlu, gizli, RGB/gri dolgu, üzerine baskı, karışım modu | 0 | 0 |
| Çalışma yüzeyi dışına taşan yol | 0 | 0 |
| PDF: görüntü / yazı tipi | 0 / 0 | 0 / 0 |
| SVG: XML geçerli, `<image>` | evet, 0 | evet, 0 |

**Bulunan kusurların kaynağı:**

| Kaynak | Kusur | Düzeltme |
|---|---|---|
| ALFA yazı logosu | 22 yolun başlangıç noktası tekrarlanmış ama "kapalı" işaretlenmemiş (PDF'ten içe aktarma) | Fazla nokta kaldırıldı, tutamaç korundu, yol kapatıldı |
| Işıma ve derinlik | Ofset sonrası kalan 1 boş nokta, 1 açık parça, sıfır alanlı 2 kırıntı ve üst üste noktalar (toplam 6 düzeltme) | Silindi veya birleştirildi |
| FIRST (resmî EPS) | 1 boş nokta (görünmez) | Silindi. Logonun görünümü değişmedi. |
| FYEV (resmî SVG) | 9 kapanış noktası tekrarı | Birleştirildi. Logonun görünümü değişmedi. |

- Düzeltme `forma_v12.jsx` içindeki `tidy()` adımıyla yapılıyor; her üretimde yeniden çalışır.
- **Görünüm aynı kaldı:** Düzeltme öncesi ve sonrası PDF'ler 300 dpi'de karşılaştırıldı. En büyük piksel farkı 6/255 (kenar yumuşatması); fark eden piksel oranı %0. *(Test edildi)*

**Kalan küçük yollar (hata değil):**
- 1 pt²'den küçük 74 yol var. Bunlar gerçek ayrıntılar:
  - okul rozetinin harf parçaları ve noktaları (50)
  - ışıma ve derinlikte harf içi boşlukların küçük ofsetleri (15)
  - FIRST ve FYEV'in küçük harfleri ve ® işareti (9)
- Çizim gerçek boyutun yaklaşık 7,5'te biri olduğundan küçük görünüyorlar; baskıda ölçekle büyürler.

## 3. UI/UX incelemesi (ui-ux-pro-max)

**Kapsam:**
- Dokunma, gezinme, form, animasyon ve performans kuralları ekran arayüzüne özgüdür; basılı formaya uygulanmaz.
- Uygulananlar: kontrast (`color-contrast`, `color-accessible-pairs`; grafik öğe için 3:1), görsel hiyerarşi (`visual-hierarchy`), tutarlılık (`consistency`), anlamsal renk adları (`color-semantic`), ürüne göre stil (`product`: Sports Team/Club) ve stil verisi (`style`: Dark Mode).

**Ölçüm:**
- Renkler son PDF'in 600 dpi görüntüsünden alındı; oranlar WCAG formülüyle hesaplandı. *(Test edildi)*
- Baskıda renkler kumaşa ve profile göre değişir; oranlar yön gösterir.

### 3.1 Kontrast

| Renk çifti | Oran | Değerlendirme |
|---|---|---|
| Beyaz ALFA logosu / gövde (#1E2636) | 15,15:1 | Çok iyi |
| Beyaz logo / ışımanın harfe en yakın, en yoğun yeri (24 kat üst üste, ~%62) | 4,01:1 | İyi (büyük grafik için ≥ 3:1). Işıma dışa doğru açılır: 12 katta 6,6:1, 6 katta 9,7:1. |
| Beyaz logo / alt kare sırası | 13,68:1 | Çok iyi |
| Okul rozeti açık mavisi / 3. sıra karesi (#17456D) | 4,89:1 | İyi |
| **Bayrak kırmızısı / 3. sıra karesi** | **2,31:1** | **Zayıf (< 3:1).** Ton farkı (kırmızı / lacivert) ayırıyor ama parlaklık yakın; uzaktan ve gri tonda dairenin kenarı kaybolur. |
| Üst kare sırası (#55C2EE) / gövde | 7,46:1 | İyi |
| 3. sıra / gövde; alt sıra / gövde | 1,53:1; 1,11:1 | Bilinçli "gövdeye karışma" kararı (şablon raporu, karar 1) |

### 3.2 Bulgular

**1. Görsel hiyerarşi – uygun.**
- Göğüste tek odak ALFA logosu: en büyük öğe, tek derinlikli ve tek belirgin ışımalı öğe.
- Rozet ve bayrak eşit boyutta ikinci düzeyde; kare deseni zemin. Kol logoları üçüncü düzeyde.
- Karelerin ışıması (2 pt) logoyla yarışmıyor.

**2. Efekt kullanımı – uygun.**
- Skill verisi spor takımı için "Vibrant & Block-based" ana stil, "Dark Mode" ve "3D" yan stil öneriyor. Dark Mode stili ışıma için "minimal glow … sparingly" diyor.
- Forma bunlara uyuyor: koyu zemin, blok desen, logoda 3B derinlik ve tek yerde belirgin ışıma.
- FIRST ve FYEV'e efekt verilmedi; marka kılavuzları değişikliği yasaklıyor.

**3. Tutarlılık – uygun.**
- Formada tek açık mavi (ALFA Açık Mavi) kullanılıyor: yaka içi, biyeler, okul rozeti, ışıma ve desen geçişinde.
- Tek lacivert: bantlar ve derinlik.

**4. Anlamsal renk adları – uygun.**
- Tüm renkler adlandırılmış global örnek: ALFA Füme Lacivert, ALFA Lacivert, ALFA Açık Mavi, Okul Kiremit, Okul Siyah, Beyaz, Türk Bayrağı Kırmızısı.
- Belgede bir de FIRST EPS'inden gelen PANTONE Cool Gray 7 C örneği var. Formada kullanılan rengi FIRST'ün kendi rengi; dokunulmadı.

**5. Bayrak kenar kontrastı – zayıf (öneri 1).**

## 4. Ön düzen önerileri

**Öneri 1 (önerim): Bayrağa 1 pt ALFA Açık Mavi kenar.**
- Bayrak dairesinin dışına ince bir halka eklenir; bayrağın kendisi değişmez.
- Kenar kontrastı 2,31:1'den 4,89:1'e çıkar; rozetin açık mavi kenarıyla aynı oranda olur.
- Rozet ve bayrak görsel olarak "eşleşmiş bir çift" olur.
- Beyaz kenar da çalışır (kontrast daha yüksek), ama formada başka beyaz çerçeve olmadığından ayrı bir öğe gibi durur. Açık mavi, formanın tek vurgu rengini tekrar eder.
- Görsel: [gorseller/forma_v12_bayrak_kenar_oneri.png](gorseller/forma_v12_bayrak_kenar_oneri.png) (1 şimdiki, 2 beyaz, 3 açık mavi; raster ön izleme).

**Öneri 2: Düzenin geri kalanı değişmesin.**
- Rozet ve bayrak 3. sıra karelerine ortalı. Logo, alt (kaybolan) sıranın üstünde koyu zeminde; rozetlerle arasında 10,6 pt boşluk var.
- Logo yukarı alınırsa rozetlere çarpar; aşağı alınırsa desenden kopar. Şu anki konum desenle birlikte okunuyor.

**Öneri 3: Logonun altındaki boş gövde alanı boş kalsın.**
- Yaklaşık 140 pt yükseklik var. Daha önce verilen "sponsorlar sonra" kararı için ayrılmış en uygun yer burası; şimdiden doldurulmamalı.

## 5. Uygulanmayan skill kuralları

Dokunma hedefi, gezinme, formlar, animasyon, performans, duyarlı yerleşim, odak göstergesi ve ekran okuyucu: ekran arayüzüne özgü; basılı forma için geçerli değil.

## 6. Kararlar (kullanıcıyla, 2026-11-28)

| Öneri | Karar |
|---|---|
| 1. Bayrağa kenar | Eklenmeyecek; bayrak olduğu gibi kalır (kenar kontrastı 2,31:1 bilinerek) |
