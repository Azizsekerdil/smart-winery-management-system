# Tek asamali imaj: platform ek bagimlilik getirmez, mevcut requirements yeterlidir.
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/uygulama/packages/core:/uygulama/packages/identity:/uygulama/packages/policy_engine:/uygulama/packages/hsp_core:/uygulama/apps/api

WORKDIR /uygulama

COPY deploy/requirements.txt ./requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

COPY packages ./packages
COPY apps ./apps
COPY rulepacks ./rulepacks

# Kok olmayan kullanici: konteyner icinde yazma yuzeyi daraltilir.
RUN useradd --create-home --uid 10001 acp && mkdir -p /uygulama/data && chown -R acp /uygulama
USER acp

EXPOSE 8020
HEALTHCHECK --interval=30s --timeout=5s --start-period=10s \
    CMD python -c "import urllib.request;urllib.request.urlopen('http://127.0.0.1:8020/saglik')"

CMD ["uvicorn", "acp_api.main:app", "--host", "0.0.0.0", "--port", "8020"]
