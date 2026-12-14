BEGIN;
INSERT INTO staging_v2.hecho_linea_pedido VALUES
 (999,999,'2026-01-01',1,1,NULL,'demo',NULL,NULL,false,1,0,0,NULL);
DO $$
DECLARE antes bigint; fallo boolean := false;
BEGIN
 SELECT count(*) INTO antes FROM dw_v2.etl_ejecucion;
 BEGIN
   CALL staging_v2.cargar_lote();
 EXCEPTION WHEN foreign_key_violation THEN
   fallo := true;
 END;
 IF NOT fallo THEN RAISE EXCEPTION 'Se esperaba un error de integridad'; END IF;
 IF (SELECT count(*) FROM dw_v2.etl_ejecucion) <> antes THEN RAISE EXCEPTION 'Una carga fallida registró éxito'; END IF;
 IF EXISTS (SELECT 1 FROM dw_v2.hecho_linea_pedido WHERE id_linea=999) THEN RAISE EXCEPTION 'Se publicaron filas inválidas'; END IF;
END $$;
ROLLBACK;
