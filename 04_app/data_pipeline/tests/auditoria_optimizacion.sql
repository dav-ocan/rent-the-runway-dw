-- Consultas representativas de las operaciones reales de WarehouseRepository,
-- con filtros concretos y sin unir hechos de diferente grano.
EXPLAIN (ANALYZE, BUFFERS)
SELECT count(*) AS pedidos, count(DISTINCT o.id_cliente) AS clientes
FROM dw_v2.hecho_pedido o
LEFT JOIN dw_v2.dim_plan pl ON pl.id_plan=o.id_plan
LEFT JOIN dw_v2.dim_geografia g ON g.id_geografia=o.id_geografia
WHERE o.fecha_creacion BETWEEN DATE '2025-01-01' AND DATE '2025-12-31';

EXPLAIN (ANALYZE, BUFFERS)
SELECT to_char(p.fecha_pago,'YYYY-MM') AS periodo,sum(p.monto_reconocido) AS cobros
FROM dw_v2.hecho_pago p
WHERE p.fecha_pago BETWEEN DATE '2025-01-01' AND DATE '2025-12-31'
AND p.estado='completado' AND p.monto_reconocido IS NOT NULL
AND (p.id_pedido IN (SELECT o.id_pedido FROM dw_v2.hecho_pedido o) OR p.id_pedido IS NULL)
GROUP BY 1 ORDER BY 1;

EXPLAIN (ANALYZE, BUFFERS)
SELECT pr.disenador,count(*) AS solicitudes
FROM dw_v2.hecho_linea_pedido l JOIN dw_v2.hecho_pedido o ON o.id_pedido=l.id_pedido
JOIN dw_v2.dim_prenda pr ON pr.id_talla=l.id_talla
WHERE o.fecha_creacion BETWEEN DATE '2025-01-01' AND DATE '2025-12-31'
GROUP BY pr.disenador ORDER BY solicitudes DESC,pr.disenador LIMIT 10;
