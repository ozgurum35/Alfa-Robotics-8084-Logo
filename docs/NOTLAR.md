# ALFA Robotics 8084 – Logo Notları

## Güncel durum (2026-11-29)
- **ALFA 202502 (MEB) ve ALFA FRC 8084 robotlu logoları (2026-11-29, yayında):** ikisi aynı tasarım (`rozet_yeni.badge`): lacivert daire, 8 pt açık mavi halka, kurt sol üst (ışıma + 3B), robot sağ, silik devre, üstte ALFA ROBOTICS tam yarım daire (−90°…+90°), altta takım numarası; Orbitron Bold 38 pt, sıfırın çizgisi `title_font` ile kaldırıldı. Fark yalnız robot ve numara: 202502 goBILDA STEP + kırmızı plaka (Arial Bold), 8084 "2024 Tchaikovsky" STEP (FRC 2557; `robot_8084.py`, renkleri dosyanın kendisi; tampon kırmızı, turuncu teker ALFA Lacivert, yeşil-sarı → sarı; tampon yazısı Classic Robot).
  - Aileler: `Yeniden Olusturulan/ALFA 202502 surum ailesi/`, `ALFA FRC 8084 surum ailesi/` (88'er dosya). Üretim (`kaynak/rozet_logolar/`): `aile_meb.py <meb|frc> veri` → Illustrator COM `$.global.AILE = "<key>"; $.evalFile(aile_meb.jsx)` → `aile_meb.py <key> png` → `aile_meb_denetim.py <key>` → `yayin_aile.py <key> <etiket> <zip klasörü>`.
  - Denetim: AI / PDF / SVG / EPS'de görsel, yazı tipi, saydamlık, geçiş 0; CMYK dosyalarda RGB 0; tasarım–Illustrator farkı %0,000. Baskıda denenmedi. 52 mm'de plaka yazısı 0,74 mm, tampon yazısı 1,35 mm. Tek renk sürümler 8 px/pt eşikten çokgen, ışıma / derinlik / devre yok.
  - Yayın: `202502-v2.0`, `frc8084-v1.0` (Latest değil; v11.1.4 Latest kalır), Pages `/202502/` ve `/frc8084/`. Değişiklikte yeni etiket. Git kimliği commit'te `-c` ile verilir.
  - 8084 önbelleği `robot_8084.json` (~7,5 dk; ağ `kaynak/tmp/step_tch`, STEP depoda yok; okuyucu `step_renkli_oku.py`). Önceki SLDASM denemesi `robot_frc.*` kullanılmıyor, depoda yok.
  - Öğrenilen: z-buffer gerekir; delik yolları dış hattın tersi yönde; `setEntirePath` en çok 1000 nokta; belgeler arası kopyada parçalar önce tek grupta toplanır; robot konumu tüm kenar noktalarıyla ölçülür (seyreltme kurda değdirdi). Eski 202502 (v1.0) kararları arşivde.
- **ALFA 8084 rozeti ve eski MEB rozeti (onay bekliyor, yerel):** `Yeniden Olusturulan/Rozet Logolar/`; eski MEB dosyaları kaldırıldı (yedek `kaynak/tmp/rozet/meb_onceki_rozet`). 8084 robotu gömülü PNG (yerine ALFA FRC 8084 logosu yayınlandı); 2056 tarzı FRC robotunun "tekerler ve ön mekanizma aynısı" isteği beklemede (`robot.py`). Ayrıntı arşivde.
- **Forma (2026-11-27/28):** boş şablon `Forma/Sablon/` (`kaynak/forma_sablon.jsx`, boy/en 1,75, tüm formalar bu biçimde), logolu v12 `forma_v12.jsx`, baskı notları her işlemde güncellenir. Işıma saydamlık kullanır (baskıcıya bildir). FIRST / FYEV logoları değiştirilmez; sponsorlar sonra eklenir. Ayrıntı arşivde.

## Kalıcı kurallar
- Her işlemden sonra (kullanıcı 2026-11-20): yeni / değişen çıktıda Logo Seçici (`secici.py <etiket>`), kılavuz (`kilavuz.py <etiket>`), ana ZIP, GitHub sürümü (yeni etiket, Latest), duvar kağıdı sürüm numarası, GitHub Pages (`kaynak/pages.sh`) güncellenir; güncel `v11.1.4`. Forma ve rozet işlerinde push / yayın yalnız kullanıcı komutuyla.
- Her şey en son logoyla: sürüm tek yerde `kaynak/guncel_logo.py` (`VER`). Logo değişince duvar kağıtları dahil tüm setler yeniden üretilir.
- Bütün logolar tek ZIP (kullanıcı 2026-11-29): `ALFA-Tum-Logolar.zip`, Latest ana sürümün (v11.1.4) varlığı; üç logodan biri değişince `kaynak/tum_zip.py` ile yeniden üretilip yüklenir. Ayrı ZIP'ler de durur.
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
