#!/usr/bin/env bash
# Akilli Saraphane Yonetim Sistemi - macOS .app paketleyici.
#
# Windows paketinin (desktop/saraphane.spec) macOS karsiligi: spec dosyasi
# Windows'a ozel surum kaynagi ve .ico icerdigi icin PyInstaller burada CLI
# bayraklariyla cagrilir. Cikti: dist/Saraphane-macOS.zip
#
# Not: "set -u" BILEREK kullanilmiyor; macOS'un bash 3.2'si bos dizi acilimini
# ("${DIZI[@]}") unbound sayip patlatiyor.
set -eo pipefail

cd "$(dirname "$0")"
PROJECT_ROOT="$(pwd)"

if [[ "$(uname -s)" != "Darwin" ]]; then
  echo "HATA: macOS .app paketi bir Mac uzerinde olusturulmalidir."
  exit 1
fi

PYTHON_BIN="${PYTHON_BIN:-python3}"

# ------------------------------------------------------------- bagimliliklar
"$PYTHON_BIN" -m pip install --upgrade pip
"$PYTHON_BIN" -m pip install -r backend/requirements.txt
# Masaustu penceresi ve paketleyici requirements disinda tutulur
# (bkz. scripts/masaustu-paketle.ps1 ile ayni yaklasim).
"$PYTHON_BIN" -m pip install pywebview pyinstaller

# ------------------------------------------------------------------- arayuz
# Uygulama derlenmis arayuzu pakete gomer; frontend/dist gitignore'da oldugu
# icin CI'da her seferinde derlenir.
pushd frontend >/dev/null
npm ci --no-audit --no-fund
npm run build
popd >/dev/null

if [[ ! -f frontend/dist/index.html ]]; then
  echo "HATA: Arayuz derlemesi frontend/dist/index.html uretmedi."
  exit 1
fi

rm -rf build/macos dist/Saraphane.app dist/Saraphane-macOS.zip
mkdir -p build/macos

# --------------------------------------------------------------------- simge
# Depoda yalnizca Windows .ico var (macOS'ta GECERSIZ). PNG, simge betiginin
# cizim fonksiyonundan uretilir; olmazsa paket ikonsuz olusur.
ICON_ARGS=()
if command -v sips >/dev/null && command -v iconutil >/dev/null; then
  if "$PYTHON_BIN" -c 'import sys; sys.path.insert(0, "desktop"); import simge_uret; simge_uret.simgeyi_ciz().save("build/macos/saraphane_1024.png")'; then
    ICONSET="build/macos/Saraphane.iconset"
    mkdir -p "$ICONSET"
    for size in 16 32 128 256 512; do
      sips -z "$size" "$size" build/macos/saraphane_1024.png \
        --out "$ICONSET/icon_${size}x${size}.png" >/dev/null
      double=$((size * 2))
      sips -z "$double" "$double" build/macos/saraphane_1024.png \
        --out "$ICONSET/icon_${size}x${size}@2x.png" >/dev/null
    done
    iconutil -c icns "$ICONSET" -o build/macos/Saraphane.icns
    ICON_ARGS=(--icon "$PROJECT_ROOT/build/macos/Saraphane.icns")
  else
    echo "UYARI: Simge PNG'si uretilemedi; paket ikonsuz olusturulacak."
  fi
fi

# --------------------------------------------------------------- PyInstaller
# `app` paketi backend/ altinda; hem analiz (--paths) hem de spec duzeyindeki
# collect-submodules cagrilari icin PYTHONPATH'e eklenir.
export PYTHONPATH="$PROJECT_ROOT/backend${PYTHONPATH:+:$PYTHONPATH}"

SIGN_ARGS=()
if [[ -n "${APPLE_CODESIGN_IDENTITY:-}" ]]; then
  SIGN_ARGS=(--codesign-identity "$APPLE_CODESIGN_IDENTITY")
fi

# --add-data/--icon degerleri MUTLAK yol: --specpath kullanildigi icin goreli
# yollar spec dizinine gore cozulur ve yanlis yere bakar.
"$PYTHON_BIN" -m PyInstaller --noconfirm --clean --onedir --windowed \
  --workpath build/macos/pyinstaller --specpath build/macos \
  --name "Saraphane" \
  --osx-bundle-identifier "com.saraphane.desktop" \
  --paths "$PROJECT_ROOT/backend" \
  "${ICON_ARGS[@]}" "${SIGN_ARGS[@]}" \
  --add-data "$PROJECT_ROOT/frontend/dist:arayuz" \
  --add-data "$PROJECT_ROOT/backend/alembic:alembic" \
  --add-data "$PROJECT_ROOT/backend/alembic.ini:." \
  --add-data "$PROJECT_ROOT/docs:docs" \
  --collect-data webview \
  --collect-submodules uvicorn \
  --collect-submodules app.models \
  --collect-submodules app.api.v1 \
  --hidden-import aiosqlite \
  --hidden-import sqlalchemy.dialects.sqlite.aiosqlite \
  --hidden-import argon2 \
  --hidden-import email_validator \
  --hidden-import webview.platforms.cocoa \
  --exclude-module pytest --exclude-module mypy --exclude-module ruff \
  --exclude-module playwright --exclude-module IPython --exclude-module tkinter \
  "$PROJECT_ROOT/desktop/masaustu.py"

APP_PATH="dist/Saraphane.app"
[[ -d "$APP_PATH" ]] || { echo "HATA: $APP_PATH olusturulamadi."; exit 1; }

ditto -c -k --keepParent "$APP_PATH" "dist/Saraphane-macOS.zip"
echo "Tamamlandi: $APP_PATH"
echo "Dagitim ZIP'i: dist/Saraphane-macOS.zip"
