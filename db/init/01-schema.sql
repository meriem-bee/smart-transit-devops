-- =====================================================================
-- Smart Transit & QR Ticketing — schéma de la base PostgreSQL
-- Propriétaire : Étudiant 2 (Database & Storage Engineer)
--
-- Exécuté AUTOMATIQUEMENT par l'image officielle postgres au PREMIER
-- démarrage (dossier /docker-entrypoint-initdb.d), quand le volume est vide.
-- Idempotent (IF NOT EXISTS) : on peut le relancer sans erreur.
-- Les colonnes correspondent exactement aux modèles SQLAlchemy de l'étudiant 1.
-- =====================================================================

CREATE TABLE IF NOT EXISTS tickets (
    id              VARCHAR(36) PRIMARY KEY,
    passenger_name  VARCHAR(100) NOT NULL,
    passenger_email VARCHAR(120) NOT NULL,
    origin          VARCHAR(80)  NOT NULL,
    destination     VARCHAR(80)  NOT NULL,
    travel_date     DATE         NOT NULL,
    price           FLOAT        NOT NULL,
    status          VARCHAR(20)  NOT NULL DEFAULT 'VALID',
    created_at      TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT now(),
    used_at         TIMESTAMP WITH TIME ZONE,

    CONSTRAINT ck_tickets_status  CHECK (status IN ('VALID', 'USED', 'CANCELLED')),
    CONSTRAINT ck_tickets_price   CHECK (price >= 0),
    CONSTRAINT ck_tickets_used_at CHECK ((status = 'USED') = (used_at IS NOT NULL))
);

CREATE INDEX IF NOT EXISTS ix_tickets_status      ON tickets (status);
CREATE INDEX IF NOT EXISTS ix_tickets_travel_date ON tickets (travel_date);

COMMENT ON TABLE tickets         IS 'Réservations / tickets (booking-service)';
COMMENT ON COLUMN tickets.status IS 'VALID -> USED (une seule fois) ou CANCELLED';

-- Pas de clé étrangère vers tickets : on enregistre aussi les scans de
-- QR falsifiés (ticket_id NULL) et de tickets inexistants (NOT_FOUND).
CREATE TABLE IF NOT EXISTS validations (
    id           SERIAL PRIMARY KEY,
    ticket_id    VARCHAR(36),
    gate_id      VARCHAR(50)  NOT NULL,
    result       VARCHAR(30)  NOT NULL,
    message      VARCHAR(200) NOT NULL,
    validated_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT now(),

    CONSTRAINT ck_validations_result CHECK (result IN (
        'ACCEPTED', 'ALREADY_USED', 'INVALID_QR', 'NOT_FOUND',
        'CANCELLED', 'EXPIRED', 'SERVICE_UNAVAILABLE', 'ERROR'))
);

CREATE INDEX IF NOT EXISTS ix_validations_ticket_id    ON validations (ticket_id);
CREATE INDEX IF NOT EXISTS ix_validations_result       ON validations (result);
CREATE INDEX IF NOT EXISTS ix_validations_validated_at ON validations (validated_at);

COMMENT ON TABLE validations IS 'Historique des scans aux portiques (validation-service)';