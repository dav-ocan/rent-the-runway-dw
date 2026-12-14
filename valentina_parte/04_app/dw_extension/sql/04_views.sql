BEGIN;
-- Vista alternativa a los hechos detallados; no sumar ambos conjuntos.
CREATE VIEW analytics_v2.hecho_alquiler AS
SELECT l.fecha_creacion AS fecha, l.id_talla, l.id_centro, p.tipo_pedido, p.id_plan, p.id_geografia,
 SUM(l.cantidad_solicitada) AS unidades_solicitadas, SUM(l.cantidad_asignada) AS unidades_asignadas,
 SUM(l.cantidad_cancelada) AS unidades_canceladas,
 COUNT(*) FILTER (WHERE l.talla_respaldo) AS unidades_talla_respaldo,
 SUM(l.dias_uso_previstos) AS dias_uso_previstos
FROM dw_v2.hecho_linea_pedido l JOIN dw_v2.hecho_pedido p ON p.id_pedido=l.id_pedido
GROUP BY l.fecha_creacion,l.id_talla,l.id_centro,p.tipo_pedido,p.id_plan,p.id_geografia;
CREATE VIEW analytics_v2.inventario_ultimo_snapshot AS
SELECT i.* FROM dw_v2.hecho_inventario i
WHERE i.fecha_snapshot=(SELECT max(fecha_snapshot) FROM dw_v2.hecho_inventario);
CREATE VIEW analytics_v2.pedidos_mensuales AS
SELECT date_trunc('month',fecha_creacion)::date AS mes, COUNT(*) AS pedidos
FROM dw_v2.hecho_pedido GROUP BY 1;
COMMIT;
