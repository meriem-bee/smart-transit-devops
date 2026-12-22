# Contrat d'interface — Smart Transit & QR Ticketing

Auteur : Étudiant 1. Toute modification de ce contrat doit être annoncée à l'équipe.

## Services

| Service            | Port conteneur | Port local (Compose) | Nom DNS interne      |
|--------------------|----------------|----------------------|----------------------|
| booking-service    | 8000           | 8001                 | booking-service      |
| validation-service | 8000           | 8002                 | validation-service   |
| PostgreSQL         | 5432           | —                    | postgres             |

## booking-service

| Méthode | Chemin                              | Rôle                                         | Codes                 |
|---------|-------------------------------------|----------------------------------------------|-----------------------|
| GET     | /health                             | Vivant ? (status, service, version)          | 200                   |
| GET     | /metrics                            | Métriques Prometheus                         | 200                   |
| POST    | /bookings                           | Créer une réservation (+ qr_payload)         | 201, 422              |
| GET     | /bookings?limit=50                  | Lister                                       | 200                   |
| GET     | /bookings/{id}                      | Détail                                       | 200, 404              |
| GET     | /bookings/{id}/qr                   | Image PNG du QR                              | 200, 404              |
| POST    | /bookings/{id}/cancel               | Annuler                                      | 200, 404, 409         |
| POST    | /internal/tickets/{id}/consume      | INTERNE (en-tête X-Internal-Token)           | 200, 401, 404, 409, 410 |

## validation-service

| Méthode | Chemin                    | Rôle                                   | Codes                    |
|---------|---------------------------|----------------------------------------|--------------------------|
| GET     | /health                   | Liveness                               | 200                      |
| GET     | /ready                    | Readiness (booking-service joignable)  | 200, 503                 |
| GET     | /metrics                  | ticket_validations_total{result}       | 200                      |
| POST    | /validate                 | {"qr_payload": "...", "gate_id": "..."} | 200, 400, 404, 409, 503 |
| GET     | /validations?ticket_id=   | Historique                             | 200                      |
| GET     | /stats                    | Totaux par résultat                    | 200                      |

Résultats possibles : ACCEPTED, ALREADY_USED, INVALID_QR, NOT_FOUND, CANCELLED, EXPIRED, SERVICE_UNAVAILABLE.

## Variables d'environnement

| Variable            | Services            | Kubernetes | Exemple                      |
|---------------------|---------------------|------------|------------------------------|
| POSTGRES_HOST       | les deux            | ConfigMap  | postgres                     |
| POSTGRES_PORT       | les deux            | ConfigMap  | 5432                         |
| POSTGRES_DB         | les deux            | ConfigMap  | transit                      |
| POSTGRES_USER       | les deux            | Secret     | transit                      |
| POSTGRES_PASSWORD   | les deux            | Secret     | (jamais dans Git)            |
| QR_SECRET           | les deux, même valeur | Secret   | chaîne aléatoire longue      |
| INTERNAL_API_TOKEN  | les deux, même valeur | Secret   | chaîne aléatoire longue      |
| BOOKING_SERVICE_URL | validation          | ConfigMap  | http://booking-service:8000  |
| APP_VERSION         | les deux            | Deployment | tag de l'image (Jenkins)     |
| TICKET_PRICE        | booking             | ConfigMap  | 50.0                         |

## Format du QR

`TKT:<ticket_id>:<signature>` avec signature = HMAC-SHA256(QR_SECRET, ticket_id), 32 premiers caractères hex.

## Schéma de la base

Voir `db/init/01-schema.sql` (tables `tickets` et `validations`, créées automatiquement au démarrage).
