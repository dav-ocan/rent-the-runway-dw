-- Entorno aislado. Ejecutar solamente en una base de pruebas designada.
BEGIN;
CREATE SCHEMA dw_v2;
CREATE SCHEMA analytics_v2;
CREATE SCHEMA staging_v2;
COMMIT;
