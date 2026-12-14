BEGIN;
CREATE TABLE dw_v2.dim_tiempo (
 fecha date PRIMARY KEY, dia smallint NOT NULL, dia_semana smallint NOT NULL,
 nombre_dia text NOT NULL, semana_iso smallint NOT NULL, anio_iso integer NOT NULL,
 mes smallint NOT NULL, nombre_mes text NOT NULL, trimestre smallint NOT NULL, anio integer NOT NULL
);
CREATE TABLE dw_v2.dim_cliente (
 id_cliente bigint PRIMARY KEY, codigo_anonimo text NOT NULL UNIQUE, fecha_registro date
);
CREATE TABLE dw_v2.dim_prenda (
 id_talla bigint PRIMARY KEY, nombre_talla text, id_estilo bigint, estilo text,
 id_disenador bigint, disenador text, precio_compra_referencia numeric(12,2)
);
CREATE TABLE dw_v2.dim_categoria (id_categoria bigint PRIMARY KEY, nombre text NOT NULL);
CREATE TABLE dw_v2.puente_estilo_categoria (
 id_estilo bigint NOT NULL, id_categoria bigint NOT NULL REFERENCES dw_v2.dim_categoria(id_categoria),
 PRIMARY KEY (id_estilo, id_categoria)
);
CREATE TABLE dw_v2.dim_centro (id_centro bigint PRIMARY KEY, nombre text, ubicacion text);
CREATE TABLE dw_v2.dim_geografia (id_geografia text PRIMARY KEY, codigo_postal text, ciudad text, estado text);
CREATE TABLE dw_v2.dim_plan (id_plan bigint PRIMARY KEY, nombre text, envios_por_mes integer, prendas_por_envio integer, precio_mensual numeric(12,2), acceso_closet text);
CREATE TABLE dw_v2.dim_tipo_pedido (tipo_pedido text PRIMARY KEY);
COMMIT;
