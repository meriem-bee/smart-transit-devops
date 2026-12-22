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
- Interface web simple : page réservation (port 8001) et page portique (port 8002), en plus de Swagger.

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

### Prérequis

Git, Docker Desktop ; pour Kubernetes : minikube et kubectl.

```bash
git clone https://github.com/meriem-bee/smart-transit-devops.git
cd smart-transit-devops
cp .env.example .env        # remplacer toutes les valeurs change-me (jamais commité)
```

### 1. Docker Compose (en local)

```bash
docker compose up -d --build     # construire et démarrer PostgreSQL + les 2 services
docker compose ps                # les 3 conteneurs doivent être (healthy)
./scripts/demo.sh                # démo : réservation, QR, scan accepté, 2e scan refusé, faux QR refusé
docker compose logs -f           # afficher les logs
docker compose down              # arrêter (les données restent dans le volume pgdata)
docker compose down -v           # tout effacer, volume compris
```

| Service    | URL                    | Swagger                    |
|------------|------------------------|----------------------------|
| Booking    | http://localhost:8001  | http://localhost:8001/docs |
| Validation | http://localhost:8002  | http://localhost:8002/docs |

### 2. Pipeline Jenkins (CI/CD)

```bash
minikube start
cd jenkins && docker compose up -d --build   # Jenkins sur http://localhost:8090
```

Le pipeline se déclenche automatiquement à chaque merge dans `main` (détail des stages : section de l'étudiante 4).

### 3. Kubernetes (minikube)

```bash
minikube start
./scripts/k8s-create-secret.sh                     # crée le Secret transit-secret depuis .env
./scripts/k8s-deploy.sh smarttransitteam <tag>     # ex. 2-8d76754
kubectl get pods,svc,pvc                           # 3 pods Running, PVC Bound
minikube service booking-service --url             # URL d'accès (laisser la fenêtre ouverte)
minikube service validation-service --url
./scripts/demo.sh <url-booking> <url-validation>
kubectl scale deployment validation-service --replicas=2   # scaling
kubectl logs deploy/validation-service             # monitoring : logs
kubectl top pods                                   # monitoring : CPU / mémoire
```

Extension monitoring (optionnelle) :

```bash
kubectl create secret generic grafana-secret --from-literal=admin-password='<mot-de-passe>'
kubectl apply -f k8s/monitoring/                   # Prometheus + Grafana
kubectl port-forward svc/prometheus 9090:9090
kubectl port-forward svc/grafana 3000:3000
```

## Images Docker publiées

Tags : `<build>-<commit>` (version déployée), `<commit>`, `latest`.

- https://hub.docker.com/r/smarttransitteam/booking-service
- https://hub.docker.com/r/smarttransitteam/validation-service

## Rôles et contributions

### Étudiant 1 — Meriem Benchabane : Application / API & Service Developer

- Architecture applicative (booking-service + validation-service + PostgreSQL).
- booking-service (FastAPI) : réservations, QR signés HMAC-SHA256 (PNG), annulation,
  consommation atomique d'un ticket via un endpoint interne.
- validation-service (FastAPI) : vérification de la signature, appel HTTP au booking-service,
  refus des tickets déjà utilisés / annulés / expirés / falsifiés, historique, statistiques.
- Communication inter-services : REST, URL par nom de service, en-tête X-Internal-Token.
- Configuration 100 % par variables d'environnement ; aucun secret dans le dépôt.
- 23 tests pytest exécutés par Jenkins (dont les pages web) ; démo de test en échec (`demo/failing-test`).
- /health, /ready, /metrics (ticket_validations_total).
- Interface web simple (page `/` de chaque service) : réservation avec QR à copier ou télécharger, portique avec scan par code ou par photo du QR (jsQR).
- Docs : docs/api-contract.md, scripts/demo.sh. PR #1, #4, #5, #16 à #18, #30 et #32.
- Ressources : documentation officielle (FastAPI, SQLAlchemy, Pydantic, httpx) et assistance
  d'un outil d'IA ; code relu, testé et compris (section 10 du sujet).

### Étudiante 2 — FERIEL DIDOUCHE : Database & Storage Engineer

- Conception du schéma PostgreSQL (`tickets` et `validations`) avec contraintes CHECK et index.
- Création des vues SQL de reporting (`v_tickets_by_status`, `v_validations_daily`, `v_suspicious_scans`).
- Écriture des requêtes d'administration (`db/queries.sql`).
- Développement des scripts de sauvegarde et restauration (`scripts/db-backup.sh` et `scripts/db-restore.sh`).
- Configuration de PostgreSQL dans Docker Compose (initialisation automatique et persistance des données).
- Développement des manifests Kubernetes PostgreSQL (`PersistentVolumeClaim`, `Deployment`, `Service` et `ConfigMap` d'initialisation).
- Validation du fonctionnement sur Kubernetes : initialisation des scripts SQL, persistance des données et intégration avec les services.

**Fichiers principaux :**
- `db/init/01-schema.sql`
- `db/init/02-views.sql`
- `db/queries.sql`
- `scripts/db-backup.sh`
- `scripts/db-restore.sh`
- `k8s/postgres/pvc.yaml`
- `k8s/postgres/deployment.yaml`
- `k8s/postgres/service.yaml`
- `k8s/postgres/init-configmap.yaml`

**PR :** #2

### Étudiant 3 — Lina ABDELLALI : Containerization Engineer

- Création et configuration des Dockerfiles pour booking-service et validation-service.
- Utilisation de builds multi-stage avec des images Python slim pour réduire la taille des images.
- Configuration des utilisateurs non-root pour améliorer la sécurité des conteneurs.
- Ajout des healthchecks et des arguments de version des applications.
- Configuration des fichiers `.dockerignore`.
- Création et configuration de `docker-compose.yml` pour orchestrer PostgreSQL et les deux services.
- Configuration des réseaux Docker pour permettre la communication entre les services.
- Configuration de la persistance des données PostgreSQL avec un volume Docker nommé.
- Configuration des dépendances entre services et des limites de ressources.
- Construction et publication des images Docker sur Docker Hub :
  - `smarttransitteam/booking-service:2-8d76754`
  - `smarttransitteam/validation-service:2-8d76754`
- Tests réalisés : état healthy des conteneurs, communication inter-services et persistance des données après redémarrage.
- Analyse des vulnérabilités des images avec Docker Scout.
- Instructions Docker Compose : voir « Installation et exécution », partie 1.

### Étudiante 4 — Feriel KACED : CI/CD Engineer

**Pipeline Jenkins (`Jenkinsfile`)** — déclenché automatiquement à chaque merge dans `main` (poll SCM toutes les ~2 min).

| # | Stage | Ce qu'il fait |
|---|---|---|
| 1 | Checkout | clone le commit ; `TAG = <numéro de build>-<commit court>` (ex. `13-97b7bdd`) |
| 2 | Build | un venv par service + `pip install`, compilation |
| 3 | Test | `pytest` + rapport JUnit ; **un échec ARRÊTE le pipeline** |
| 4 | Build Docker Images | `docker build --build-arg APP_VERSION=$TAG` |
| 5 | Tag Images | tags `$TAG`, `<commit court>` et `latest` (jamais `latest` seul) |
| 6 | Push Images | Docker Hub `smarttransitteam/…`, 3 tentatives en cas de coupure réseau |
| 7 | Deploy | `scripts/k8s-deploy.sh $REGISTRY $TAG` + `kubectl rollout status` |
| + | Smoke Test | `scripts/smoke-test.sh` : version servie dans le cluster = version construite |

- **Jenkins en conteneur** : `jenkins/Dockerfile` (Jenkins LTS + Python, client Docker, kubectl, plugins) et `jenkins/docker-compose.yml` (socket Docker, réseau `minikube`, port 8090).
- **Credentials Jenkins** (aucun secret dans Git) : `dockerhub` (token), `kubeconfig` (fichier secret, généré par `scripts/make-jenkins-kubeconfig.sh`).
- **Lancer** : `minikube start` **puis** `cd jenkins && docker compose up -d --build` → http://localhost:8090
- **Démos** : pipeline réussi (#9), test en échec qui bloque le déploiement (#10), mise à jour visible sans coupure (#13), rollback.
- **Fichiers** : `Jenkinsfile`, `jenkins/`, `scripts/make-jenkins-kubeconfig.sh`, `scripts/smoke-test.sh`
- **PR** : `feature/jenkins` (#6), `feature/cd-deploy` (#10), `fix/push-retry` (#13)

### Étudiant 5 — Houda MEDJEBEUR : Kubernetes & Monitoring Engineer

- Manifests des 2 APIs (`k8s/app/`) : Deployment + Service, image versionnée
  (`__REGISTRY__` / `__TAG__` remplacés au déploiement), probes liveness `/health`
  et readiness (`/ready` pour validation-service), rolling update sans coupure
  (maxUnavailable 0, maxSurge 1), non-root (uid 1001), requests/limits.
- ConfigMap `transit-config` (configuration non sensible) ; Secret `transit-secret`
  créé depuis `.env` par `scripts/k8s-create-secret.sh` (jamais commité).
- `scripts/k8s-deploy.sh` : déploie ConfigMap → PostgreSQL → 2 APIs et attend
  `rollout status` ; idempotent, appelé par le stage Deploy de Jenkins.
- Intégration et tests de `k8s/postgres/` (étudiante 2) : PVC, script SQL d'init, vues.
- Démos testées : accès, communication entre services, scaling à 2 replicas
  (répartition visible dans les logs), récupération d'un pod (données conservées
  grâce au PVC), monitoring (logs, events, `kubectl top`).
- Extension monitoring (`k8s/monitoring/`) : Prometheus (découverte des pods annotés,
  3 alertes : BookingServiceDown, ValidationServiceDown, FraudeQRSuspecte) et Grafana
  (source et tableau de bord provisionnés, mot de passe dans le Secret `grafana-secret`).
- Cluster de test k3d (PC 8 Go) ; démo finale sur minikube.
- Fichiers : `k8s/app/*.yaml`, `k8s/monitoring/*.yaml`, `scripts/k8s-deploy.sh`,
  `scripts/k8s-create-secret.sh`. PR #7 et #9 ; reviews des PR #1 et #8 ; tests de la PR #2.
- Ressources : documentation officielle Kubernetes, k3d, Prometheus et Grafana, et
  assistance d'un outil d'IA ; tout a été relu, testé et compris (section 10 du sujet).
- Instructions Kubernetes : voir « Installation et exécution », partie 3.

## Ressources

Documentation officielle (FastAPI, SQLAlchemy, Docker, Jenkins, Kubernetes, Prometheus, Grafana).
Outils d'IA utilisés comme assistance ; tout le code a été relu, testé et compris par l'équipe
(section 10 du sujet).

## Livrables

- Rapport final : `docs/rapport-final.pdf`
- Captures d'écran : `docs/screenshots/`