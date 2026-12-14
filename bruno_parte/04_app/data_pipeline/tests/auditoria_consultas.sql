\set ON_ERROR_STOP on
SET TIME ZONE 'UTC';
SELECT 'pedidos' indicador,(SELECT count(*) FROM oltp.pedido)::numeric oltp,(SELECT count(*) FROM dw_v2.hecho_pedido)::numeric dw
UNION ALL SELECT 'líneas', (SELECT count(*) FROM oltp.linea_pedido), (SELECT count(*) FROM dw_v2.hecho_linea_pedido)
UNION ALL SELECT 'pagos',(SELECT count(*) FROM oltp.pago),(SELECT count(*) FROM dw_v2.hecho_pago)
UNION ALL SELECT 'asignadas',(SELECT count(*) FROM oltp.linea_pedido WHERE unidad_fisica_id IS NOT NULL),(SELECT sum(cantidad_asignada) FROM dw_v2.hecho_linea_pedido)
UNION ALL SELECT 'canceladas',(SELECT count(*) FROM oltp.linea_pedido WHERE estado='cancelada'),(SELECT sum(cantidad_cancelada) FROM dw_v2.hecho_linea_pedido)
UNION ALL SELECT 'clientes recurrentes',(SELECT count(*) FROM (SELECT cliente_id FROM oltp.pedido GROUP BY cliente_id HAVING count(*)>=2) x),(SELECT count(*) FROM (SELECT id_cliente FROM dw_v2.hecho_pedido GROUP BY id_cliente HAVING count(*)>=2) x)
UNION ALL SELECT 'inventario total',(SELECT count(*) FROM oltp.unidad_fisica),(SELECT count(*) FROM analytics_v2.inventario_ultimo_snapshot)
UNION ALL SELECT 'disponibles',(SELECT count(*) FROM oltp.unidad_fisica WHERE estado='disponible'),(SELECT count(*) FROM analytics_v2.inventario_ultimo_snapshot WHERE estado='disponible')
UNION ALL SELECT 'cobros',(SELECT sum(monto) FROM oltp.pago WHERE estado='completado'),(SELECT sum(monto_reconocido) FROM dw_v2.hecho_pago WHERE estado='completado')
UNION ALL SELECT 'ticket',(SELECT sum(p.monto)/count(DISTINCT p.pedido_id) FROM oltp.pago p JOIN oltp.pedido o ON o.id=p.pedido_id WHERE p.estado='completado' AND p.fecha_pago::date BETWEEN '2024-01-01' AND '2026-12-01' AND o.fecha_creacion::date BETWEEN '2024-01-01' AND '2026-12-01'),(SELECT sum(p.monto_reconocido)/count(DISTINCT p.id_pedido) FROM dw_v2.hecho_pago p JOIN dw_v2.hecho_pedido o ON o.id_pedido=p.id_pedido WHERE p.estado='completado' AND p.fecha_pago BETWEEN '2024-01-01' AND '2026-12-01' AND o.fecha_creacion BETWEEN '2024-01-01' AND '2026-12-01');
SELECT count(*) AS fk_totales,count(*) FILTER (WHERE convalidated) AS fk_validadas FROM pg_constraint WHERE contype='f' AND connamespace IN ('oltp'::regnamespace,'dw_v2'::regnamespace);
