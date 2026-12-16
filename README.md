# Smart Transit & QR Ticketing System

Projet final DevOps & Cloud Computing — 5e année Génie Logiciel — Projet 2.
Système simplifié de billetterie de transport : réservation, ticket QR unique et signé,
validation au portique, un ticket ne peut être utilisé qu'une seule fois.

## Équipe

| Étudiant | Nom | Rôle |
|---|---|---|
| 1 | Meriem BENCHABANE | Application / API & Service Developer |
| 2 | FERIEL DIDOUCHE | Database & Storage Engineer |
| 3 | Lina ABDELLALI | Containerization Engineer |
| 4 | Feriel KACED | CI/CD Engineer |
| 5 | Houda MEDJEBEUR | Kubernetes & Monitoring Engineer |

## Fonctionnalités

- Créer une réservation passager (paiement simulé).
- Générer un QR code unique, signé HMAC-SHA256, pour chaque ticket.
- Valider un ticket à partir de son QR ; refuser un QR falsifié.
- Empêcher la double utilisation (UPDATE atomique en base, testé avec 10 scans simultanés).
- Enregistrer réservations et validations ; statistiques et métrique `ticket_validations_total`.

## Technologies

Python 3.12, FastAPI, SQLAlchemy, Pydantic, PostgreSQL 16, Docker, Docker Compose, Jenkins,
Docker Hub, Kubernetes (minikube), Prometheus et Grafana, pytest.

## Architecture

```mermaid
flowchart LR
    P[Passager<br/>Swagger / curl] -->|POST /bookings| B[booking-service<br/>FastAPI :8000<br/>réservations + QR]
    G[Portique] -->|POST /validate| V[validation-service<br/>FastAPI :8000<br/>vérification HMAC]
    V -->|POST /internal/tickets/id/consume<br/>X-Internal-Token| B
    B -->|tickets| DB[(PostgreSQL 16<br/>volume / PVC)]
    V -->|validations| DB
    PR[Prometheus] -. /metrics .-> B
    PR -. /metrics .-> V
```

Chaîne DevOps : Code → GitHub → Jenkins (tests) → images Docker → Docker Hub → Kubernetes → monitoring.

## Installation et exécution

Prérequis : Git, Docker Desktop, (pour Kubernetes) minikube et kubectl.

```bash
git clone https://github.com/meriem-bee/smart-transit-devops.git
cd smart-transit-devops
cp .env.example .env        # remplacer toutes les valeurs change-me
```

- **Docker Compose** : voir la section de l'étudiant 3 ci-dessous.
- **Pipeline Jenkins** : voir la section de l'étudiant 4.
- **Kubernetes** : voir la section de l'étudiant 5.
- **Démo** : `./scripts/demo.sh` (réservation, QR, scan accepté, 2e scan refusé, faux QR refusé).

### Utilisation

| Service    | URL (Compose)          | Swagger                    |
|------------|------------------------|----------------------------|
| Booking    | http://localhost:8001  | http://localhost:8001/docs |
| Validation | http://localhost:8002  | http://localhost:8002/docs |

## Images Docker publiées

Tags : `<build>-<commit>` (version déployée), `<commit>`, `latest`.

- https://hub.docker.com/r/smarttransitteam/booking-service
- https://hub.docker.com/r/smarttransitteam/validation-service

## Rôles et contributions

<!-- Chaque étudiant colle ici la section de son guide (étape "Écrire ta section du README"). -->

### Étudiant 1 — Meriem Benchabane : Application / API & Service Developer
- Architecture applicative (booking-service + validation-service + PostgreSQL).
- booking-service (FastAPI) : réservations, QR signés HMAC-SHA256 (PNG), annulation,
  consommation atomique d'un ticket via un endpoint interne.
- validation-service (FastAPI) : vérification de la signature, appel HTTP au booking-service,
  refus des tickets déjà utilisés / annulés / expirés / falsifiés, historique, statistiques.
- Communication inter-services : REST, URL par nom de service, en-tête X-Internal-Token.
- Configuration 100 % par variables d'environnement ; aucun secret dans le dépôt.
- 20 tests pytest exécutés par Jenkins ; démo de test en échec (`demo/failing-test`).
- /health, /ready, /metrics (ticket_validations_total).
- Docs : docs/api-contract.md, docs/init.sql, scripts/demo.sh. PR #1, #4 et #5.
- Ressources : documentation officielle (FastAPI, SQLAlchemy, Pydantic, httpx) et assistance
  d'un outil d'IA ; code relu, testé et compris (section 10 du sujet).

### Étudiant 2
### Étudiant 3
### Étudiant 4
### Étudiant 5

## Ressources

Documentation officielle (FastAPI, SQLAlchemy, Docker, Jenkins, Kubernetes, Prometheus, Grafana).
Outils d'IA utilisés comme assistance ; tout le code a été relu, testé et compris par l'équipe
(section 10 du sujet).

## Livrables

- Rapport final : `docs/rapport-final.pdf`
- Captures d'écran : `docs/screenshots/`
