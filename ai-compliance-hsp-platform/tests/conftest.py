"""Test altyapısı.

Her test dosyası kendi geçici SQLite dosyasını kullanır: paylaşılan durum,
kiracı izolasyonu testlerini yanlışlıkla geçirebilirdi.
"""
from __future__ import annotations

import contextlib
import os
import tempfile
import uuid
from pathlib import Path

import pytest

os.environ.setdefault("ACP_JWT_GIZLI", "test-anahtari-yalnizca-testte-32-bayttan-uzun-olmali")
os.environ["ACP_ORTAM"] = "test"

_GECICI = Path(tempfile.gettempdir()) / f"acp-test-{uuid.uuid4().hex}.db"
os.environ["ACP_VERITABANI_URL"] = f"sqlite+aiosqlite:///{_GECICI.as_posix()}"


@pytest.fixture(scope="session", autouse=True)
def _temizle():
    yield
    # Windows'ta motor bağlantıyı hâlâ tutuyorsa dosya silinemez; testin
    # sonucunu bu etkilememeli (dosya geçici dizinde kalır).
    with contextlib.suppress(OSError, PermissionError):
        _GECICI.unlink(missing_ok=True)


@pytest.fixture
async def oturum():
    from acp_core.db import Taban, motor, oturum_fabrikasi

    async with motor().begin() as baglanti:
        await baglanti.run_sync(Taban.metadata.create_all)
    async with oturum_fabrikasi()() as o:
        yield o


@pytest.fixture
async def istemci():
    from acp_api.main import app
    from httpx import ASGITransport, AsyncClient

    # lifespan elle çalıştırılır: ASGITransport lifespan olaylarını taşımaz.
    async with (
        AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as c,
        app.router.lifespan_context(app),
    ):
        yield c
