# One ZIP with every ALFA logo (user 2026-11-29: "Logoların hepsi tek zip te olsun"), from the published release ZIPs.
#   python tum_zip.py <folder with the three ZIPs> <main zip> <frc zip> <202502 zip>   -> ALFA-Tum-Logolar.zip there
import sys
import zipfile

D, *SRC = sys.argv[1:]
FOLDERS = ("ALFA Robotics 8084 Logo", "ALFA FRC 8084 Logo", "ALFA 202502 Logo")
with zipfile.ZipFile(f"{D}/ALFA-Tum-Logolar.zip", "w", zipfile.ZIP_DEFLATED) as out:
    for folder, src in zip(FOLDERS, SRC, strict=True):
        z = zipfile.ZipFile(f"{D}/{src}"); n = 0
        for i in z.infolist():
            if not i.is_dir():
                name = i.filename if i.filename.startswith(folder + "/") else folder + "/" + i.filename
                out.writestr(name, z.read(i)); n += 1
        print(folder, n, "dosya")
