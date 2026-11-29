#!/usr/bin/env bash
# Publish the logo picker on GitHub Pages: gh-pages branch = current logo family folder + index.html (the picker).
# usage: kaynak/pages.sh   (run after secici.py; needs push access)
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
VER="$(cd "$ROOT/kaynak" && python -c "import guncel_logo; print(guncel_logo.VER)")"
SRC="$ROOT/Yeniden Olusturulan/$VER surum ailesi"
TMP="$(mktemp -d)"
cp -r "$SRC/." "$TMP/"
cp "$SRC/ALFA 8084 - Logo Secici.html" "$TMP/index.html"
# the ALFA 202502 and ALFA FRC 8084 logos: their own pickers under /202502/ and /frc8084/
for P in "ALFA 202502:202502" "ALFA FRC 8084:frc8084"; do
  D="$TMP/${P#*:}"; mkdir -p "$D"
  cp -r "$ROOT/Yeniden Olusturulan/${P%%:*} surum ailesi/." "$D/"
  cp "$D/${P%%:*} - Logo Secici.html" "$D/index.html"
done
touch "$TMP/.nojekyll"
cd "$TMP"
git init -q -b gh-pages
git add -A
git -c user.name=ozgurum35 -c user.email=ozgurum35@users.noreply.github.com commit -q -m "Logo Secici $VER"
git push -q --force "$(git -C "$ROOT" remote get-url origin)" gh-pages
echo "gh-pages <- $VER ($(git ls-files | wc -l) dosya)"
