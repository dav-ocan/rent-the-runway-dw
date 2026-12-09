BEGIN;
CREATE TABLE dw_v2.hecho_pedido (
 id_pedido bigint PRIMARY KEY, fecha_creacion date NOT NULL REFERENCES dw_v2.dim_tiempo(fecha),
 id_cliente bigint REFERENCES dw_v2.dim_cliente(id_cliente), tipo_pedido text REFERENCES dw_v2.dim_tipo_pedido(tipo_pedido),
 id_plan bigint REFERENCES dw_v2.dim_plan(id_plan), id_geografia text REFERENCES dw_v2.dim_geografia(id_geografia),
 cantidad_pedidos smallint NOT NULL DEFAULT 1 CHECK (cantidad_pedidos = 1)
);
CREATE TABLE dw_v2.hecho_linea_pedido (
 id_linea bigint PRIMARY KEY, id_pedido bigint NOT NULL REFERENCES dw_v2.hecho_pedido(id_pedido),
 fecha_creacion date NOT NULL REFERENCES dw_v2.dim_tiempo(fecha), id_talla bigint NOT NULL REFERENCES dw_v2.dim_prenda(id_talla),
 id_centro bigint REFERENCES dw_v2.dim_centro(id_centro), id_unidad_fisica bigint,
 estado_linea text, fecha_inicio_uso date, fecha_fin_uso date, talla_respaldo boolean NOT NULL,
 cantidad_solicitada smallint NOT NULL DEFAULT 1 CHECK (cantidad_solicitada = 1),
 cantidad_asignada smallint CHECK (cantidad_asignada IN (0,1)), cantidad_cancelada smallint CHECK (cantidad_cancelada IN (0,1)),
 dias_uso_previstos integer CHECK (dias_uso_previstos >= 0)
);
CREATE TABLE dw_v2.hecho_pago (
 id_pago bigint PRIMARY KEY, id_pedido bigint REFERENCES dw_v2.hecho_pedido(id_pedido),
 id_cliente bigint REFERENCES dw_v2.dim_cliente(id_cliente), fecha_pago date NOT NULL REFERENCES dw_v2.dim_tiempo(fecha),
 concepto text, estado text, monto_original numeric(14,2) NOT NULL CHECK (monto_original >= 0),
 monto_reconocido numeric(14,2), moneda char(3)
);
CREATE TABLE dw_v2.hecho_inventario (
 fecha_snapshot date NOT NULL REFERENCES dw_v2.dim_tiempo(fecha), id_unidad_fisica bigint NOT NULL,
 id_talla bigint NOT NULL REFERENCES dw_v2.dim_prenda(id_talla), id_centro bigint REFERENCES dw_v2.dim_centro(id_centro),
 estado text, cantidad_unidades smallint NOT NULL DEFAULT 1 CHECK (cantidad_unidades = 1),
 PRIMARY KEY (fecha_snapshot,id_unidad_fisica)
);
CREATE TABLE dw_v2.etl_ejecucion (
 id_ejecucion bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY, inicio timestamptz NOT NULL DEFAULT now(), fin timestamptz,
 estado text NOT NULL CHECK (estado IN ('en_proceso','exitosa','fallida')),
 tabla text, extraidos bigint, cargados bigint, rechazados bigint, mensaje text, fecha_snapshot date
);
COMMIT;
