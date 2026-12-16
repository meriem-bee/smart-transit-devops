# =====================================================================
# Dockerfile du validation-service — Étudiant 3 (Containerization Engineer)
# Multi-stage : l'étape "builder" installe les dépendances, l'image finale
# ne garde que le résultat -> image plus petite et sans outils de build.
# =====================================================================

# ---- Étape 1 : installation des dépendances
FROM python:3.12-slim AS builder
ENV PIP_NO_CACHE_DIR=1 PIP_DISABLE_PIP_VERSION_CHECK=1
WORKDIR /build

# Installation des dépendances
COPY requirements.txt .
RUN pip install --prefix=/install -r requirements.txt

# ---- Étape 2 : image d'exécution
FROM python:3.12-slim

# Version injectée au build par Jenkins
ARG APP_VERSION=dev
LABEL org.opencontainers.image.title="Smart Transit - Validation Service" \
      org.opencontainers.image.version="${APP_VERSION}" \
      org.opencontainers.image.source="https://github.com/meriem-bee/smart-transit-devops"

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    APP_VERSION=${APP_VERSION}

WORKDIR /app
COPY --from=builder /install /usr/local

# Utilisateur non-root (sécurité)
RUN useradd --create-home --uid 1001 appuser
COPY --chown=appuser:appuser app ./app
USER appuser

EXPOSE 8000

# Docker vérifie toutes les 15 s que l'API répond sur /health
HEALTHCHECK --interval=15s --timeout=3s --start-period=20s --retries=3 \
    CMD python -c "import urllib.request;urllib.request.urlopen('http://localhost:8000/health')" || exit 1

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
