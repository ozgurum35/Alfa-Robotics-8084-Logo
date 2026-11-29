# ALFA Robotics 8084 – Logo Notları

## Güncel durum (2026-11-29)
- **ALFA 202502 (MEB robot yarışması) logosu – 1D seçildi (kullanıcı: "logo 1d olsun"; "özgün ALFA logosu gibi ai, svg, png, pdf, rozet vb. üretilsin"), yalnız yerel:** lacivert daire, beyaz alan yok, kurt sol üst, goBILDA STEP robotu sağ alt (çakışmaz, sadeleştirilmez), devre hatları, başlık Classic Robot. Aile: `Yeniden Olusturulan/ALFA 202502 surum ailesi/` – `Logo` ve `Logo Kare` (Renkli, Koyu zemin = 12 pt beyaz kenar, Tek renk lacivert / beyaz), `Profil`, `Rozet A4` (70 mm kesim, 52 mm logo, 6'lı, sembol kopyası); .ai/.svg/.pdf/Baskı CMYK .pdf, PNG 512–4096, rozette ayrıca .eps ve 300/600 dpi.
  - Üretim (`kaynak/rozet_logolar/`): `aile_meb.py veri` → Illustrator'da `aile_meb.jsx` (COM `$.evalFile`) → `aile_meb.py png` → `aile_meb_denetim.py`. Tasarım `rozet_yeni.py` (`meb_badge`, düzenler `LAYOUTS_1`), robot `robot_step.py` (önbellek `robot_meb_step.json`; STEP ve ağ `kaynak/tmp/step_starterbot`, depoda yok).
  - Denetim: 86 dosya; raster/font 0, CMYK dosyalarda RGB 0, Lacivert 100/82/36/23, tasarımla fark yok, rozet çapı 52,05 mm. Baskıda ve baskıcıda denenmedi.
  - Tek renk sürümler 8 px/pt görselden eşiklenip çokgene çevrildi (parlaklık %50); robot ayrıntısı küçük boyutta kapanabilir.
  - **1D3 üretildi (2026-11-29, onaylı kararlar):** yeni göz, kurt 0,76 / robot 280 pt, beyaz ortak kontur, kurtta ışıma + 3B, robotta 3,5 pt derinlik (saydamlıksız opak vektör, `kurt_rafine.py`), kırmızı kabartma 202502 plakası (Arial Bold, dik oran; Classic Robot denendi, okunmadı; iki teker arasında, 4 mm sola alındı; `plaka.py`), 14 silik devre (1,3 pt; Rozet A4'te 1,8 pt), başlık 38 pt (özgün harf aralığı 0,05 em; kullanıcı "sıkı yapma"), sol alt boş, tek renk sade (ışıma / derinlik / devre yok). Küçük boy sürümü istenmedi. `meb_badge` = `v1d`. Aile yeniden üretildi, denetim temiz: `docs/ALFA 202502 denetim raporu.md`. Eski aile yedeği `kaynak/tmp/rozet/aile_meb_onceki`. Işıma 20 pt ve buz rengi değişmedi (kullanıcı). GitHub'da `202502-v1.0` sürümü (Latest değil; kullanıcı "orijinal logo gibi yayınla"): tek ZIP, Logo Seçici, kılavuz (bağlantılar etikete gider, bu yüzden aile depoda), Pages `/202502/`. Üretim `yayin_202502.py <etiket> <zip klasörü>`; değişiklikte yeni etiket. Git kimliği bu bilgisayarda tanımlı değil: commit, önceki commit'in kimliğiyle `-c` ile yapılır (kullanıcı onayladı).
  - Deneme turunda yalnız `rozet_yeni.py` önizlemesi; aile yalnız onaydan sonra üretilir. Bekleyen onay: çıktıların commit'i, push / GitHub yayını, `Rozet Logolar`daki eski MEB dosyaları.
  - Öğrenilen: bölge çizimi z-buffer ister (üçgenleri merkez derinliğiyle boyamak teker göbeğini kapattı); delik yolları dış hattın tersi yönde kalmalı (hepsini aynı yöne çevirmek delikleri doldurdu); Illustrator `setEntirePath` en çok 1000 nokta; belgeler arası kopyada parçalar önce kaynakta tek grupta toplanır.
- **ALFA 8084 rozeti ve eski MEB rozeti (onay bekliyor, yerel):** `Yeniden Olusturulan/Rozet Logolar/`; eski MEB dosyaları kaldırıldı (yedek `kaynak/tmp/rozet/meb_onceki_rozet`). 8084 robotu hâlâ gömülü PNG; 2056 tarzı FRC robotunun "tekerler ve ön mekanizma aynısı" isteği beklemede (`robot.py`). Ayrıntı arşivde.
- **Forma (2026-11-27/28):** boş şablon `Forma/Sablon/` (`kaynak/forma_sablon.jsx`, boy/en 1,75, tüm formalar bu biçimde), logolu v12 `forma_v12.jsx`, baskı notları her işlemde güncellenir. Işıma saydamlık kullanır (baskıcıya bildir). FIRST / FYEV logoları değiştirilmez; sponsorlar sonra eklenir. Ayrıntı arşivde.

## Kalıcı kurallar
- Her işlemden sonra (kullanıcı 2026-11-20): yeni / değişen çıktıda Logo Seçici (`secici.py <etiket>`), kılavuz (`kilavuz.py <etiket>`), ana ZIP, GitHub sürümü (yeni etiket, Latest), duvar kağıdı sürüm numarası, GitHub Pages (`kaynak/pages.sh`) güncellenir; güncel `v11.1.4`. Forma ve rozet işlerinde push / yayın yalnız kullanıcı komutuyla.
- Her şey en son logoyla: sürüm tek yerde `kaynak/guncel_logo.py` (`VER`). Logo değişince duvar kağıtları dahil tüm setler yeniden üretilir.
- Duvar kağıtları tek ZIP: `duvar-<logo etiketi>`, üretici `kaynak/duvar_zip.py`. Live Photo yapılmaz.
- Rozet A4 ana logo ZIP'inin parçasıdır; ayrı rozet sürümü olmaz.
- Depo public: `ozgurum35/Alfa-Robotics-8084-Logo`. Font lisans nedeniyle depoda yok; kişisel görseller ve FYEV eski dosyaları yayınlanmaz.
- Renk: Lacivert 100/82/36/23, Açık Mavi 58/4/1/0, Buz 22/2/12/0 (FOGRA39). Açık küçük işler, sürüm ailesi geçmişi, 3D setleri: arşivde.

## v10 kararları (özet)
- Renkler: Lacivert `#003A6F`, Açık Mavi `#63C4F2` (özgün `#80CFF4` ile v8 `#47B9EF` arası), Buz `#D0E9E8` (özgünle aynı).
- İç hat kuralı: iç kavis = dış kavis − kontur; verilemiyorsa iç köşe 1 pt. Çene çevresi 10 pt; kurdun altı ve 8084 üstü şerit 8 pt; çerçeve 14 pt.
- "Özgündeki gibi" denen yerler özgün düğümlerle birebir: göz (hattan ayrık), sol yele kıvrımı, boyun bıçağı (+ boğaz hattı bıçak ucuna varır, 4 pt sağa), sol buz yele (sol kenarı çerçeve iç yayında, 8 pt yukarı, uç 6 pt uzun), kulak (üst basamak düzeltildi), sırt çizgisi tek kavis.
- ROBOTICS: özgün gibi yatay %117 (eğim 17,2°), bandın üst köşelerinde başlar/biter. 8084: 18,5 pt. Kalkan 6 teğet noktalı daireye oturur. Kesim köşeleri keskin.

## Tasarım kararları (v5–v8, bir kısmı v10'da değişti)
- Yazı açısı 15° = Classic Robot italik açısı; harf gövdeleri tam dikey.
- Kalkan: yay + doğru, simetrik; çerçeve 14 pt gerçek öteleme; alt uç yarıçapı 20 pt. Alt panelin üst şeridi 6,5 pt (8084 alanı büyüsün diye).
- ALFA: yükseklik 62 pt, çizgi 18 pt, iki uzun dış A bacağı 21 pt (kullanıcı isteği), A bacakları ±24°, L = F genişliği. F kolları arası 6,5 pt.
- ROBOTICS 13,5 pt (bant 23 pt, kenar payı 15 pt); 8084 16,75 pt. Classic Robot Bold Italic, bozulmadan.
- Kurt başı doğru ve yaylardan kuruldu; burun dış hattı 14 pt tam öteleme. Ağız ve çene özgün çizime göre (v8, kullanıcı isteği): oyuk dudak, köşede iki tüy çentiği, çene dış hattı üstte 7, önde 10, altta ve boğazda 12 pt.
- Alın çerçevenin iç kenarına yaslı (çerçeve = dış hat).
- Kapalı göz özgün virgül biçiminde ama ayrı bir alan (hatla kesişmez, 3/6 pt kaydırıldı). Soldaki göz ve kulak özgün biçimin yumuşatılmış hali, 5 pt aşağıda (v8; badem göz denemesi geri alındı).
- Tek lacivert siluet; gök ve buz alanları üstünde. Lacivert lacivertin üstüne binmez.
- Burun–çerçeve birleşimlerindeki yuvarlatma 3 pt (kullanıcı küçük istedi).
- Yele 1 (sol alt) buz kaldı: kurdun siluetinin içinde; sol kenarı çerçeveye 6,5 pt paralel.
- Daire (A düzeni, kullanıcı buna döndü): kalkan ekseninde, R 193,7 pt; burun, alt uç ve iki A bacağı teğet. Boşluklar eşit değil (sol 40, sağ 10, üst 27, alt 0 pt). Gizli kılavuz katmanında; kullanıcı sonunda kaldırmak istiyor.
- Renkler: Lacivert #003A6F, Açık Mavi #47B9EF, Buz #EBF7FC (global renk örnekleri).

## Bilinenler / açık konular
- Koyu zemin, tek renk ve küçük boyut sürümleri yok; CMYK/Pantone tanımlı değil.
- Yele 2 (çift bıçak) özgün biçimin yumuşatılmış hali; baştan çizilmedi.
- Classic Robot lisansı: kişisel/ticari olmayan kullanım ücretsiz; ticari kullanım lisans gerektirir.
- Başarısız yöntemler: dış sınırı kare yapıp daireyi ortalamak (v9: A bacakları ±28° açıldı, kullanıcı güzel bulmadı; `patch9.py`); boşluk kapatmak için kalkanı genişletmek (köşeler daireden taştı, kurt bozuldu); alt çeneyi döndürüp sıkıştırmak; ince çubuk çene (kullanıcı beğenmedi); tam yuvarlak uçlu kalın çene (sopa gibi durdu); çene altında düz parça + dirsek, düz kama çene, ince hilal göz (kullanıcı beğenmedi, eskisine benzer istedi); dudak ve çene hatlarını 44° açıyla kurmak (ağız kapandı, 58° yapıldı).
