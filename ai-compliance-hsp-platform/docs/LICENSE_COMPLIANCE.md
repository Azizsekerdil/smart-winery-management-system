# Lisans Uyumu

## Bu platformun kendi bağımlılıkları

Yeni bağımlılık **eklenmedi**. Platform, mevcut sanal ortamdaki paketleri kullanır:
FastAPI, Starlette, Pydantic v2, SQLAlchemy 2, Alembic, argon2-cffi, PyJWT, httpx,
uvicorn, aiosqlite, pytest.

Gerekçe: her yeni bağımlılık yeni bir lisans yükümlülüğü ve yeni bir tedarik zinciri
yüzeyi demektir. Phase 0-2 için gerekmedi.

## Durum: REVIEW_REQUIRED

Depodaki `THIRD_PARTY_LICENSES.md` GPL/AGPL/LGPL bağımlılık olmadığını beyan ediyor.
Bu beyan **makine tarafından doğrulanmamıştır**:

- SBOM üretilmedi (Phase 3)
- Transitive bağımlılıkların lisansları taranmadı
- `UNKNOWN` / `NOASSERTION` lisanslı paket var mı bilinmiyor

Prompt'un değişmez kuralı gereği bilinmeyen lisans serbest sayılmaz. Bu yüzden mevcut
durum "uyumlu" değil, `REVIEW_REQUIRED` olarak raporlanır.

## Kural paketlerinin telif durumu

`rulepacks/*.json` dosyaları mevzuat **metni içermez**; yalnızca kurala işaret eden
başlık, kısa açıklama ve resmî kaynak bağlantısı taşır. Resmî metinlerin kopyalanması
ayrı bir telif ve atıf değerlendirmesi gerektirir ve bilinçli olarak yapılmamıştır.

Kaynak alanlarındaki `dogrulandi: false` işareti, URL'nin resmî kuruma ait olduğunu ama
madde metninin ve tarihlerin bu makinede teyit edilmediğini gösterir. Bir uzman kaynağı
açıp doğrulamadan paket APPROVED yapılmamalıdır; yapılırsa API yanıtı uyarı döndürür.

## Ürünün kendi IP durumu

Depoya henüz lisans atanmamıştır ve bu bilinçli bir karardır (bkz. kök `README.md`).
Platform kapalı kaynak ticari ürüne dönüştürülebilir; bu yüzden kopyalanan hiçbir
copyleft kod parçası bulunmamalıdır. Phase 3 tarayıcısının ilk görevlerinden biri bunu
doğrulamaktır.
