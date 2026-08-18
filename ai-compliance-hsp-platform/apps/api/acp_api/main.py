"""FastAPI uygulaması."""
from __future__ import annotations

from contextlib import asynccontextmanager

from acp_core.config import ayarlar
from acp_core.errors import KiraciAyrimiIhlali, YetkiYok
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from .baslangic import ilk_kurulum, semayi_olustur
from .kayit import KAYIT
from .routers import denetim, hsp, kimlik, kurallar


@asynccontextmanager
async def yasam(app: FastAPI):
    await semayi_olustur()
    sayi = KAYIT.paketleri_yukle()
    app.state.paket_sayisi = sayi

    from acp_core.db import oturum_fabrikasi
    async with oturum_fabrikasi()() as o:
        await ilk_kurulum(o)
    yield


def uygulama_olustur() -> FastAPI:
    a = ayarlar()
    app = FastAPI(
        title=a.uygulama_adi,
        version=a.surum,
        description=(
            "Katman A: uyum kanıtı. Katman B: Human Sovereignty Protocol — "
            "makinenin bir insan üzerinde ne yapmaya yetkili olduğu eylemden önce kararlaştırılır."
        ),
        lifespan=yasam,
    )

    @app.exception_handler(YetkiYok)
    async def _yetki(_: Request, hata: YetkiYok):
        return JSONResponse({"kod": hata.kod}, status_code=403)

    @app.exception_handler(KiraciAyrimiIhlali)
    async def _kiraci(_: Request, hata: KiraciAyrimiIhlali):
        return JSONResponse({"kod": hata.kod}, status_code=403)

    @app.get("/saglik", tags=["sistem"])
    async def saglik() -> dict:
        return {
            "durum": "ok",
            "surum": a.surum,
            "ortam": a.ortam,
            "kural_paketi": len(KAYIT.paketler),
        }

    for modul in (kimlik, kurallar, hsp, denetim):
        app.include_router(modul.yonlendirici)
    return app


app = uygulama_olustur()
