# ALFA Robotics 8084 – Logo

FRC takımı ALFA Robotics 8084'ün kurtlu amblemi ve yazı logosunun parametrik Python betikleriyle yeniden çizimi. Çıktı Illustrator `.ai` (düzenlenebilir yollar, global renk örnekleri).

**Bütün logoları indir (tek ZIP, 3 logo, 464 dosya):** [ALFA-Tum-Logolar.zip](https://github.com/ozgurum35/Alfa-Robotics-8084-Logo/releases/download/v11.1.4/ALFA-Tum-Logolar.zip)

## Klasörler
- `ALFA LOGO-2026.ai`, `ALFA LOGO 2-2026.ai` – özgün dosyalar (dokunulmaz).
- `Yeniden Olusturulan/` – üretilen sürümler. **Güncel logo: v11.1** (`ALFA 8084 - Amblem v11.1.ai`, `ALFA 8084 - Yazi Logo v11.1.ai`, hazır dosyalar `v11.1 surum ailesi/`). Eski sürümler karşılaştırma için durur. İndirmek için [Releases](https://github.com/ozgurum35/Alfa-Robotics-8084-Logo/releases) sayfasına bakın.
- `Yeniden Olusturulan/ALFA FRC 8084 surum ailesi/` – ALFA FRC 8084 robotlu logosu (kurt, FRC robotu, ALFA ROBOTICS 8084). **Logoyu indir:** [ALFA-FRC-8084-Logo-v1.0.zip](https://github.com/ozgurum35/Alfa-Robotics-8084-Logo/releases/download/frc8084-v1.0/ALFA-FRC-8084-Logo-v1.0.zip) ([sürüm sayfası](https://github.com/ozgurum35/Alfa-Robotics-8084-Logo/releases/tag/frc8084-v1.0), [Logo Seçici](https://ozgurum35.github.io/Alfa-Robotics-8084-Logo/frc8084/)).
- `Yeniden Olusturulan/ALFA 202502 surum ailesi/` – ALFA 202502 (MEB robot yarışması) logosu. **Logoyu indir:** [ALFA-202502-Logo-v2.0.zip](https://github.com/ozgurum35/Alfa-Robotics-8084-Logo/releases/download/202502-v2.0/ALFA-202502-Logo-v2.0.zip) ([sürüm sayfası](https://github.com/ozgurum35/Alfa-Robotics-8084-Logo/releases/tag/202502-v2.0), [Logo Seçici](https://ozgurum35.github.io/Alfa-Robotics-8084-Logo/202502/)).
- `Yeniden Olusturulan/Forma/` – takım forması v12 (tamamı vektör, baskı notları `BASKI NOTLARI.md`), firma logoları `Logolar/<Firma>/`. **Formayı indir:** [ALFA-8084-Forma-v12.zip](https://github.com/ozgurum35/Alfa-Robotics-8084-Logo/releases/download/forma-v12/ALFA-8084-Forma-v12.zip) ([sürüm sayfası](https://github.com/ozgurum35/Alfa-Robotics-8084-Logo/releases/tag/forma-v12)).
- `kaynak/` – parametrik kaynak ve araçlar (ayrıntı: `docs/DEVIR v10-2.md`).
- `kaynak/v10_calisma/` – v10 karar turunun soru/sonuç görselleri ve varyant PDF'leri.
- `docs/` – proje notları ve devir belgeleri. **Okuma sırası:** `docs/DEVIR v10.md` → `docs/DEVIR v10-2.md` → `docs/NOTLAR.md`.

## Gereksinimler
- Python 3.12, `pymupdf`, `pillow`, `numpy`, `fonttools`.
- Font: Classic Robot Bold Italic (`.otf`) – lisans nedeniyle depoda **yok**; yerelde `E:/2026 masaüstü/Classic Robot/`. Ortam değişkeni `ALFA_FONT` ile başka yol verilebilir.
- `.ai` üretimi: Windows + Adobe Illustrator (COM + JSX). Bulut ortamında yalnızca PDF/PNG önizleme üretilebilir (font varsa).

## Çalıştırma (`kaynak/` içinde)
```
sh run.sh                      # mk5.py + design5.py -> emblem.json, emblem_check.pdf, ...
sh gv.sh x0 y0 x1 y1 zoom ad   # ızgaralı yakın görünüm (tmp/ad.png)
sh var.sh out.pdf dosya 's/eski/yeni/'   # varyant üret, kaynağı geri yükle
python soru.py out.png "baslik" x0 y0 x1 y1 yukseklik "Etiket=pdf" ...
```
