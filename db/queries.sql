-- =====================================================================
-- Requêtes utiles pour la démo et la soutenance — Étudiant 2
-- Lancer : docker compose exec postgres psql -U transit -d transit
-- puis copier une requête, ou : \i /chemin/queries.sql
-- =====================================================================
-- 1. Lister les tables et leur taille
SELECT relname AS table, n_live_tup AS lignes,
 pg_size_pretty(pg_total_relation_size(relid)) AS taille
FROM pg_stat_user_tables ORDER BY relname;
-- 2. Les 10 derniers tickets
SELECT id, passenger_name, origin, destination, travel_date, status, created_at
FROM tickets ORDER BY created_at DESC LIMIT 10;
-- 3. Tickets par statut (vue)
SELECT * FROM v_tickets_by_status;
-- 4. Validations par jour et par résultat (vue)
SELECT * FROM v_validations_daily ORDER BY day DESC, result;
-- 5. Historique complet d'un ticket (remplacer l'id)
SELECT t.id, t.status, t.used_at, v.gate_id, v.result, v.validated_at
FROM tickets t LEFT JOIN validations v ON v.ticket_id = t.id
WHERE t.id = 'REMPLACER-PAR-UN-ID'
ORDER BY v.validated_at;
-- 6. Scans suspects (vue)
SELECT * FROM v_suspicious_scans ORDER BY validated_at DESC LIMIT 20;
-- 7. Prouver la règle "un seul passage" : aucun ticket ne doit avoir 2 ACCEPTED
SELECT ticket_id, COUNT(*) AS acceptations
FROM validations WHERE result = 'ACCEPTED'
GROUP BY ticket_id HAVING COUNT(*) > 1; -- doit renvoyer 0 ligne
-- 8. Vérifier les contraintes d'intégrité définies dans 01-schema.sql
SELECT conname, pg_get_constraintdef(oid)
FROM pg_constraint WHERE conrelid IN ('tickets'::regclass, 'validations'::regclass);
-- 9. Nettoyage (gestion des données) : supprimer l'historique de plus de 90 jours
-- DELETE FROM validations WHERE validated_at < now() - interval '90 days';