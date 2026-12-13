
# Multi-stage build : installation des dependances
FROM python:3.12-slim AS builder

ENV PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

WORKDIR /build

COPY requirements.txt .
RUN pip install --prefix=/install -r requirements.txt

# Image finale
FROM python:3.12-slim

ARG APP_VERSION=dev

LABEL org.opencontainers.image.title="Smart Transit - Validation Service" \
      org.opencontainers.image.version="${APP_VERSION}" \
      org.opencontainers.image.source="https://github.com/meriem-bee/smart-transit-devops"

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    APP_VERSION=${APP_VERSION}

WORKDIR /app

COPY --from=builder /install /usr/local

# Utilisateur non-root
RUN useradd --create-home --uid 1001 appuser

COPY --chown=appuser:appuser app ./app

USER appuser

EXPOSE 8000

# Vérification de disponibilité de l'API
HEALTHCHECK --interval=15s --timeout=3s --start-period=30s --retries=3 \
    CMD python -c "import urllib.request;urllib.request.urlopen('http://localhost:8000/health')" || exit 1

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
