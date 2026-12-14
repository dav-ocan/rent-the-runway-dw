-- Solo para la reconstrucción sintética oltp y DW de desarrollo en la MISMA base.
-- psql -v corte=2026-12-01 -f etl/01_cargar.sql
BEGIN;
SET LOCAL TIME ZONE 'UTC';
CREATE TEMP TABLE parametros_etl AS SELECT :'corte'::date corte;
DO $$ BEGIN IF EXISTS (SELECT 1 FROM parametros_etl WHERE corte>CURRENT_DATE OR corte<'2024-01-01') THEN RAISE EXCEPTION 'Corte inválido'; END IF; END $$;
DO $$ BEGIN
 IF EXISTS(SELECT 1 FROM oltp.pedido p JOIN oltp.suscripcion s ON s.id=p.suscripcion_id WHERE p.fecha_creacion<s.fecha_inicio OR (s.fecha_fin IS NOT NULL AND p.fecha_creacion>s.fecha_fin)) THEN RAISE EXCEPTION 'Pedido fuera de vigencia de suscripción'; END IF;
 IF EXISTS(SELECT 1 FROM oltp.linea_pedido a JOIN oltp.linea_pedido b ON a.id<b.id AND a.unidad_fisica_id=b.unidad_fisica_id AND daterange(a.fecha_inicio_uso,a.fecha_fin_uso,'[]') && daterange(b.fecha_inicio_uso,b.fecha_fin_uso,'[]') WHERE a.estado<>'cancelada' AND b.estado<>'cancelada' AND a.fecha_inicio_uso IS NOT NULL AND a.fecha_fin_uso IS NOT NULL AND b.fecha_inicio_uso IS NOT NULL AND b.fecha_fin_uso IS NOT NULL) THEN RAISE EXCEPTION 'Asignaciones incompatibles'; END IF;
END $$;
DELETE FROM staging_v2.hecho_inventario; DELETE FROM staging_v2.hecho_pago; DELETE FROM staging_v2.hecho_linea_pedido; DELETE FROM staging_v2.hecho_pedido;
DELETE FROM staging_v2.puente_estilo_categoria; DELETE FROM staging_v2.dim_categoria; DELETE FROM staging_v2.dim_cliente; DELETE FROM staging_v2.dim_prenda;
DELETE FROM staging_v2.dim_centro; DELETE FROM staging_v2.dim_geografia; DELETE FROM staging_v2.dim_plan; DELETE FROM staging_v2.dim_tipo_pedido; DELETE FROM staging_v2.dim_tiempo;
INSERT INTO staging_v2.dim_tiempo
SELECT d::date,extract(day from d)::int,extract(isodow from d)::int,
 (ARRAY['lunes','martes','miércoles','jueves','viernes','sábado','domingo'])[extract(isodow from d)::int],
 extract(week from d)::int,extract(isoyear from d)::int,extract(month from d)::int,
 (ARRAY['enero','febrero','marzo','abril','mayo','junio','julio','agosto','septiembre','octubre','noviembre','diciembre'])[extract(month from d)::int],
 extract(quarter from d)::int,extract(year from d)::int
FROM parametros_etl,generate_series('2024-01-01'::date,corte,'1 day') d;
INSERT INTO staging_v2.dim_cliente SELECT id,'CLI-'||id,fecha_registro::date FROM oltp.cliente WHERE fecha_registro::date <= (SELECT corte FROM parametros_etl);
INSERT INTO staging_v2.dim_prenda SELECT t.id,t.nombre_talla,e.id,e.nombre,d.id,d.nombre,e.precio_compra_referencia FROM oltp.talla t JOIN oltp.estilo e ON e.id=t.estilo_id JOIN oltp.disenador d ON d.id=e.disenador_id;
INSERT INTO staging_v2.dim_categoria SELECT id,nombre FROM oltp.categoria;
INSERT INTO staging_v2.puente_estilo_categoria SELECT estilo_id,categoria_id FROM oltp.estilo_categoria;
INSERT INTO staging_v2.dim_centro SELECT id,nombre,ubicacion FROM oltp.centro_cumplimiento;
-- Geografía sintética; clave normalizada y hash no contienen dirección exacta.
INSERT INTO staging_v2.dim_geografia SELECT DISTINCT md5(lower(trim(estado))||'|'||lower(trim(ciudad))||'|'||lower(trim(codigo_postal))),lower(trim(codigo_postal)),lower(trim(ciudad)),lower(trim(estado)) FROM oltp.direccion;
INSERT INTO staging_v2.dim_plan SELECT id,nombre,envios_por_mes,prendas_por_envio,precio_mensual,acceso_closet FROM oltp.plan_suscripcion;
INSERT INTO staging_v2.dim_tipo_pedido SELECT DISTINCT tipo_pedido FROM oltp.pedido WHERE fecha_creacion::date <= (SELECT corte FROM parametros_etl);
INSERT INTO staging_v2.hecho_pedido SELECT p.id,p.fecha_creacion::date,p.cliente_id,p.tipo_pedido,s.plan_id,md5(lower(trim(d.estado))||'|'||lower(trim(d.ciudad))||'|'||lower(trim(d.codigo_postal))),1
 FROM oltp.pedido p JOIN oltp.direccion d ON d.id=p.direccion_envio_id LEFT JOIN oltp.suscripcion s ON s.id=p.suscripcion_id WHERE p.fecha_creacion::date <= (SELECT corte FROM parametros_etl);
INSERT INTO staging_v2.hecho_linea_pedido SELECT l.id,l.pedido_id,p.fecha_creacion::date,l.talla_id,u.centro_cumplimiento_id,l.unidad_fisica_id,l.estado,l.fecha_inicio_uso,l.fecha_fin_uso,l.es_talla_respaldo,1,
 CASE WHEN l.unidad_fisica_id IS NOT NULL THEN 1 ELSE 0 END,CASE WHEN l.estado='cancelada' THEN 1 ELSE 0 END,
 CASE WHEN l.fecha_inicio_uso IS NOT NULL AND l.fecha_fin_uso IS NOT NULL THEN l.fecha_fin_uso-l.fecha_inicio_uso+1 END
 FROM oltp.linea_pedido l JOIN oltp.pedido p ON p.id=l.pedido_id LEFT JOIN oltp.unidad_fisica u ON u.id=l.unidad_fisica_id WHERE p.fecha_creacion::date <= (SELECT corte FROM parametros_etl);
-- Los valores de prueba son una propuesta: solo completado se reconoce, reembolsado se excluye hasta que exista evento financiero explícito.
INSERT INTO staging_v2.hecho_pago SELECT id,pedido_id,cliente_id,fecha_pago::date,concepto,estado,monto,CASE WHEN estado='completado' THEN monto ELSE NULL END,'USD' FROM oltp.pago WHERE fecha_pago::date <= (SELECT corte FROM parametros_etl);
INSERT INTO staging_v2.hecho_inventario SELECT (SELECT corte FROM parametros_etl),id,talla_id,centro_cumplimiento_id,estado,1 FROM oltp.unidad_fisica;
CALL staging_v2.cargar_lote();
COMMIT;
