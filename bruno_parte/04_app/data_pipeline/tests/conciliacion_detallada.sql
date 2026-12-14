\set ON_ERROR_STOP on
BEGIN;
SET LOCAL TIME ZONE 'UTC';
CREATE TEMP TABLE resultados(indicador text, origen numeric, destino numeric);
INSERT INTO resultados
SELECT 'pedidos', (SELECT count(*) FROM oltp.pedido), (SELECT count(*) FROM dw_v2.hecho_pedido)
UNION ALL SELECT 'líneas',(SELECT count(*) FROM oltp.linea_pedido),(SELECT count(*) FROM dw_v2.hecho_linea_pedido)
UNION ALL SELECT 'clientes con pedidos',(SELECT count(DISTINCT cliente_id) FROM oltp.pedido),(SELECT count(DISTINCT id_cliente) FROM dw_v2.hecho_pedido)
UNION ALL SELECT 'clientes recurrentes',(SELECT count(*) FROM (SELECT cliente_id FROM oltp.pedido GROUP BY 1 HAVING count(*)>=2) q),(SELECT count(*) FROM (SELECT id_cliente FROM dw_v2.hecho_pedido GROUP BY 1 HAVING count(*)>=2) q)
UNION ALL SELECT 'asignadas',(SELECT count(*) FROM oltp.linea_pedido WHERE unidad_fisica_id IS NOT NULL),(SELECT sum(cantidad_asignada) FROM dw_v2.hecho_linea_pedido)
UNION ALL SELECT 'canceladas',(SELECT count(*) FROM oltp.linea_pedido WHERE estado='cancelada'),(SELECT sum(cantidad_cancelada) FROM dw_v2.hecho_linea_pedido)
UNION ALL SELECT 'respaldo',(SELECT count(*) FROM oltp.linea_pedido WHERE es_talla_respaldo),(SELECT count(*) FROM dw_v2.hecho_linea_pedido WHERE talla_respaldo)
UNION ALL SELECT 'cobros completados',(SELECT coalesce(sum(monto),0) FROM oltp.pago WHERE estado='completado'),(SELECT coalesce(sum(monto_reconocido),0) FROM dw_v2.hecho_pago)
UNION ALL SELECT 'inventario disponible',(SELECT count(*) FROM oltp.unidad_fisica WHERE estado='disponible'),(SELECT count(*) FROM analytics_v2.inventario_ultimo_snapshot WHERE estado='disponible');
-- Cada comparación agrupada verifica ambos sentidos de EXCEPT, no solo el gran total.
INSERT INTO resultados
WITH a AS (SELECT date_trunc('month',fecha_creacion)::date k,count(*) n FROM oltp.pedido GROUP BY 1),
 b AS (SELECT date_trunc('month',fecha_creacion)::date k,count(*) n FROM dw_v2.hecho_pedido GROUP BY 1),
 diferencias AS ((TABLE a EXCEPT TABLE b) UNION ALL (TABLE b EXCEPT TABLE a))
SELECT 'diferencias pedidos por mes',0,count(*) FROM diferencias;
INSERT INTO resultados
WITH a AS (SELECT tipo_pedido k,count(*) n FROM oltp.pedido GROUP BY 1),b AS (SELECT tipo_pedido k,count(*) n FROM dw_v2.hecho_pedido GROUP BY 1),
 diferencias AS ((TABLE a EXCEPT TABLE b) UNION ALL (TABLE b EXCEPT TABLE a)) SELECT 'diferencias modalidad',0,count(*) FROM diferencias;
INSERT INTO resultados
WITH a AS (SELECT estado,concepto,count(*) n,sum(monto) v FROM oltp.pago GROUP BY 1,2), b AS (SELECT estado,concepto,count(*) n,sum(monto_original) v FROM dw_v2.hecho_pago GROUP BY 1,2),
 diferencias AS ((TABLE a EXCEPT TABLE b) UNION ALL (TABLE b EXCEPT TABLE a)) SELECT 'diferencias pagos estado y concepto',0,count(*) FROM diferencias;
INSERT INTO resultados
WITH a AS (SELECT centro_cumplimiento_id,estado,count(*) n FROM oltp.unidad_fisica GROUP BY 1,2), b AS (SELECT id_centro,estado,count(*) n FROM analytics_v2.inventario_ultimo_snapshot GROUP BY 1,2),
 diferencias AS ((TABLE a EXCEPT TABLE b) UNION ALL (TABLE b EXCEPT TABLE a)) SELECT 'diferencias inventario centro y estado',0,count(*) FROM diferencias;
INSERT INTO resultados
WITH a AS (SELECT e.disenador_id,e.id,count(*) n FROM oltp.linea_pedido l JOIN oltp.talla t ON t.id=l.talla_id JOIN oltp.estilo e ON e.id=t.estilo_id GROUP BY 1,2),
 b AS (SELECT p.id_disenador,p.id_estilo,count(*) n FROM dw_v2.hecho_linea_pedido l JOIN dw_v2.dim_prenda p ON p.id_talla=l.id_talla GROUP BY 1,2),
 diferencias AS ((TABLE a EXCEPT TABLE b) UNION ALL (TABLE b EXCEPT TABLE a)) SELECT 'diferencias demanda diseñador y estilo',0,count(*) FROM diferencias;
SELECT indicador,origen AS oltp,destino AS dw,destino-origen AS diferencia,CASE WHEN origen=destino THEN 'OK' ELSE 'ERROR' END AS estado FROM resultados ORDER BY indicador;
DO $$ BEGIN IF EXISTS(SELECT 1 FROM resultados WHERE origen IS DISTINCT FROM destino) THEN RAISE EXCEPTION 'Conciliación fallida'; END IF; END $$;
ROLLBACK;
