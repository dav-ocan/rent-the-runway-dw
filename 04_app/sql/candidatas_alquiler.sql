-- Plantillas de lectura para SQLAlchemy; parámetros :fecha_inicio y :fecha_fin_exclusiva.
-- Basadas en el DDL recibido. No ejecutadas ni validadas contra el DW del equipo.
-- La fecha del hecho es fecha de creación del pedido. Revisar reglas antes de usar.

-- Medidas a grano agregado. Las cantidades pueden solaparse.
SELECT date_trunc('month', h.fecha) AS mes,
       SUM(h.unidades_solicitadas) AS solicitadas,
       SUM(h.unidades_asignadas) AS asignadas,
       SUM(h.unidades_canceladas) AS canceladas,
       SUM(h.unidades_talla_respaldo) AS talla_respaldo,
       SUM(h.dias_uso_total) AS dias_uso_total
FROM public.hecho_alquiler AS h
WHERE h.fecha >= :fecha_inicio AND h.fecha < :fecha_fin_exclusiva
GROUP BY date_trunc('month', h.fecha)
ORDER BY mes;

-- Ranking de demanda por diseñador; solicitadas incluye canceladas y respaldo.
SELECT p.id_disenador, p.disenador,
       SUM(h.unidades_solicitadas) AS unidades_solicitadas
FROM public.hecho_alquiler AS h
JOIN public.dim_prenda AS p ON p.id_talla = h.id_talla
WHERE h.fecha >= :fecha_inicio AND h.fecha < :fecha_fin_exclusiva
GROUP BY p.id_disenador, p.disenador
ORDER BY unidades_solicitadas DESC, p.id_disenador
LIMIT :limite;
