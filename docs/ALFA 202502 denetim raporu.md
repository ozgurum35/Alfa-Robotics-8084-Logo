# ALFA 202502 logosu – denetim raporu (2026-11-29)

> **2026-11-29, v2.0:** Aşağıdaki rapor v1.0 tasarımı içindir. v2.0'da yazı Orbitron Bold (üst yarım daire ALFA ROBOTICS, altta numara, sıfır çizgisiz), halka 8 pt, robot 264 pt. ALFA 202502 ve ALFA FRC 8084 için yeniden ölçülenler: görsel / yazı tipi / saydamlık / geçiş 0 (her biri 30 AI + PDF, 10 SVG; EPS yazı tipi listesi boş), CMYK dosyada RGB 0, tasarım farkı %0,000; boşluklar (kurt–robot / kurt–yazı / robot–yazı) 202502: 11,3 / 11,1 / 10,8 pt, 8084: 12,5 / 11,1 / 27,7 pt; rozet 52,05 mm. Baskıda denenmedi.

Kapsam: `Yeniden Olusturulan/ALFA 202502 surum ailesi/` (86 dosya). Betikler: `aile_meb_denetim.py`, `denetim_1d.py`.

## 1. Çizim hatası
| Kontrol | Sonuç |
|---|---|
| Vektör | PDF ve SVG'lerde gömülü görsel 0, font / yazı 0; ana SVG'de saydamlık, gradyan, kırpma 0 |
| Alt yol denetimi (kesişme, üst üste nokta, boş alan) | 9.275 alt yol, sorun 0 |
| Çok kısa parça (<0,15 pt), robot dışında | 0 (önizlemede 20 idi) |
| Çok sivri köşe (<8°), robot dışında | 6: 4'ü göz köşesi (bilinçli), 2'si tüy ucu |
| Robotta 1 pt² altı alan | 6.016 ("sadeleştirilmez" kararı) |
| Tasarım – Illustrator farkı | ortalama 0,72 / 255; belirgin farklı piksel %0 |
| CMYK dosyalarda RGB | 0 |

## 2. Simetri ve ölçü
| Kontrol | Sonuç |
|---|---|
| Kurt ve ışıma simetrisi | sapma 0,000 pt (3B derinlik bilerek sağ alta) |
| Daire / halka | yarıçap 300,00–300,08 / 289,00–293,08 pt |
| Başlık ortası | −0,12° |
| Plaka | iki teker arasında, önünü kapatan parça yok (%100 görünür) |
| Boşluklar | kurt–robot 15,4; kurt–yazı 11,2; yazı–halka 10,9; devre–yazı 37,8 pt |
| Rozet A4 | çap 52,05 mm; ortadan sapma 0,016 mm |

## 3. İnce ayrıntı (52 mm rozet)
| Öğe | Ölçü | Yorum |
|---|---|---|
| Devre | 0,156 mm (1,8 pt; ana logo 1,3 pt) | soluk, sınırda |
| Plaka yazısı | 0,78 mm | rozette zor okunur; büyük boyda net |
| Kurt beyaz konturu | 0,29 mm | uygun |
| Başlık | 3,29 mm | uygun |

## 4. UI kuralları (ui-ux-pro-max, ui-styling)
Beceriler arayüz içindir; logoya uyan kontrast, hiyerarşi ve tutarlılık kuralları uygulandı.
- Geçti: başlık 11,5:1, plaka yazısı 5,1:1 (sınır 4,5); halka ve kurt mavisi 5,8:1.
- Bilinçli düşük: silik devre 1,95:1.
- Zayıf: plaka–zemin 2,2:1 (beyaz kontur ayırıyor); buz–beyaz tüy 1,3:1.
- Tutarlılık: robota derinlik verildi, odak ışımayla kurtta.
- Küçük boy: 64 px ve altında robot, plaka, devre okunmaz (küçük boy sürümü istenmedi).

## 5. Kalan öneriler
1. Rozet basılmadan önce tek kopya deneme baskısı: devre ve plaka yazısı sınır incelikte.
2. Değerlendirildi, değiştirilmedi (kullanıcı kararı): buz tüy rengi ve 20 pt ışıma aynı kaldı.

## Test edilmedi
Gerçek baskı, baskıcı yazılımı, kesim makinesi.
