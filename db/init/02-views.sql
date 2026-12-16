-- =====================================================================
-- Vues de reporting (gestion des données / monitoring) — Étudiant 2
-- Une vue = une requête enregistrée qu'on interroge comme une table.
-- =====================================================================

-- Nombre de tickets par statut
CREATE OR REPLACE VIEW v_tickets_by_status AS
SELECT status, COUNT(*) AS total
FROM tickets
GROUP BY status;

-- Nombre de validations par jour et par résultat
CREATE OR REPLACE VIEW v_validations_daily AS
SELECT date_trunc('day', validated_at)::date AS day,
       result,
       COUNT(*) AS total
FROM validations
GROUP BY 1, 2;

-- Tentatives de fraude : QR falsifiés ou tickets réutilisés
CREATE OR REPLACE VIEW v_suspicious_scans AS
SELECT id, ticket_id, gate_id, result, validated_at
FROM validations
WHERE result IN ('INVALID_QR', 'ALREADY_USED');