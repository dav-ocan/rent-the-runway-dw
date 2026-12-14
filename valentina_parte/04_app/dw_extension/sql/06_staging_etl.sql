BEGIN;
-- Staging se carga con extractores específicos después de acordar el DDL OLTP.
CREATE TABLE staging_v2.dim_tiempo (LIKE dw_v2.dim_tiempo INCLUDING DEFAULTS);
CREATE TABLE staging_v2.dim_cliente (LIKE dw_v2.dim_cliente INCLUDING DEFAULTS);
CREATE TABLE staging_v2.dim_prenda (LIKE dw_v2.dim_prenda INCLUDING DEFAULTS);
CREATE TABLE staging_v2.dim_categoria (LIKE dw_v2.dim_categoria INCLUDING DEFAULTS);
CREATE TABLE staging_v2.puente_estilo_categoria (LIKE dw_v2.puente_estilo_categoria INCLUDING DEFAULTS);
CREATE TABLE staging_v2.dim_centro (LIKE dw_v2.dim_centro INCLUDING DEFAULTS);
CREATE TABLE staging_v2.dim_geografia (LIKE dw_v2.dim_geografia INCLUDING DEFAULTS);
CREATE TABLE staging_v2.dim_plan (LIKE dw_v2.dim_plan INCLUDING DEFAULTS);
CREATE TABLE staging_v2.dim_tipo_pedido (LIKE dw_v2.dim_tipo_pedido INCLUDING DEFAULTS);
CREATE TABLE staging_v2.hecho_pedido (LIKE dw_v2.hecho_pedido INCLUDING DEFAULTS);
CREATE TABLE staging_v2.hecho_linea_pedido (LIKE dw_v2.hecho_linea_pedido INCLUDING DEFAULTS);
CREATE TABLE staging_v2.hecho_pago (LIKE dw_v2.hecho_pago INCLUDING DEFAULTS);
CREATE TABLE staging_v2.hecho_inventario (LIKE dw_v2.hecho_inventario INCLUDING DEFAULTS);

-- La lista de destinos y claves está fijada; los valores se leen de staging.
-- Una llamada es atómica y no borra datos ausentes de una extracción parcial.
CREATE PROCEDURE staging_v2.cargar_lote()
LANGUAGE plpgsql AS $$
DECLARE item record; columnas text; actualizaciones text; cantidad bigint;
BEGIN
 FOR item IN SELECT * FROM (VALUES
 ('dim_tiempo','fecha'),('dim_cliente','id_cliente'),('dim_prenda','id_talla'),
 ('dim_categoria','id_categoria'),('puente_estilo_categoria','id_estilo,id_categoria'),
 ('dim_centro','id_centro'),('dim_geografia','id_geografia'),('dim_plan','id_plan'),
 ('dim_tipo_pedido','tipo_pedido'),('hecho_pedido','id_pedido'),
 ('hecho_linea_pedido','id_linea'),('hecho_pago','id_pago'),
 ('hecho_inventario','fecha_snapshot,id_unidad_fisica')) AS t(tabla,claves)
 LOOP
   SELECT string_agg(quote_ident(column_name), ', ' ORDER BY ordinal_position),
          string_agg(format('%1$I = EXCLUDED.%1$I',column_name), ', ' ORDER BY ordinal_position)
            FILTER (WHERE NOT column_name = ANY(string_to_array(item.claves,',')))
   INTO columnas, actualizaciones FROM information_schema.columns
   WHERE table_schema='dw_v2' AND table_name=item.tabla;
   EXECUTE format('INSERT INTO dw_v2.%1$I (%2$s) SELECT %2$s FROM staging_v2.%1$I ON CONFLICT (%3$s) %4$s',
      item.tabla, columnas, item.claves,
      CASE WHEN actualizaciones IS NULL THEN 'DO NOTHING' ELSE 'DO UPDATE SET ' || actualizaciones END);
   GET DIAGNOSTICS cantidad = ROW_COUNT;
   INSERT INTO dw_v2.etl_ejecucion(fin,estado,tabla,cargados) VALUES (now(),'exitosa',item.tabla,cantidad);
 END LOOP;
END $$;
COMMIT;
