# -*- mode: python ; coding: utf-8 -*-
"""PyInstaller yapilandirmasi — Akilli Saraphane Yonetim Sistemi masaustu paketi.

Calistirma:
    powershell -ExecutionPolicy Bypass -File scripts\masaustu-paketle.ps1

Cikti:
    dist\Saraphane\Saraphane.exe

Not: `--onedir` (tek klasor) kullanilir, `--onefile` degil. Sebep: tek dosya
paketi her acilista ~100 MB'i gecici dizine acar; acilis birkac saniye uzar ve
antivirus yazilimlari bu davranisi sik sik karantinaya alir. Tek klasor paketi
hem hizli acilir hem de veri dizini (`data\`, `logs\`) exe'nin yaninda kalir.
"""

from pathlib import Path

from PyInstaller.utils.hooks import collect_data_files, collect_submodules

KOK = Path(SPECPATH).parent
ARAYUZ = KOK / "frontend" / "dist"

if not (ARAYUZ / "index.html").is_file():
    raise SystemExit(
        "Arayuz derlenmemis. Once calistirin:  cd frontend; npm run build"
    )

# Derlenmis arayuz paket icine `arayuz` adiyla gomulur; `settings.
# frontend_dist_path` calisma aninda `sys._MEIPASS/arayuz` yolunu okur.
veriler = [(str(ARAYUZ), "arayuz")]

# Alembic goc dosyalari sema yukseltmesi icin gereklidir.
gocler = KOK / "backend" / "alembic"
if gocler.is_dir():
    veriler.append((str(gocler), "alembic"))

# Dinamik olarak ice aktarilan moduller statik analizde gorunmez.
gizli = [
    *collect_submodules("uvicorn"),
    *collect_submodules("app.models"),
    *collect_submodules("app.api.v1"),
    "aiosqlite",
    "sqlalchemy.dialects.sqlite.aiosqlite",
    "passlib.handlers.argon2",
    "argon2",
    "email_validator",
]

veriler += collect_data_files("webview")

a = Analysis(
    [str(KOK / "desktop" / "masaustu.py")],
    pathex=[str(KOK / "backend")],
    binaries=[],
    datas=veriler,
    hiddenimports=gizli,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    # Gelistirme araclari pakete girmemeli: boyutu buyuturler ve son
    # kullanicida hicbir islevleri yoktur.
    excludes=["pytest", "mypy", "ruff", "playwright", "IPython", "tkinter"],
    noarchive=False,
    optimize=0,
)

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name="Saraphane",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=False,  # pencereli uygulama; konsol acilmaz
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=None,
)

coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=False,
    upx_exclude=[],
    name="Saraphane",
)
