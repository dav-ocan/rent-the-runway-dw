CREATE INDEX idx_pedido_fecha ON dw_v2.hecho_pedido (fecha_creacion);
CREATE INDEX idx_pedido_cliente_fecha ON dw_v2.hecho_pedido (id_cliente, fecha_creacion);
CREATE INDEX idx_linea_pedido ON dw_v2.hecho_linea_pedido (id_pedido);
CREATE INDEX idx_linea_fecha_talla ON dw_v2.hecho_linea_pedido (fecha_creacion, id_talla);
CREATE INDEX idx_pago_fecha ON dw_v2.hecho_pago (fecha_pago);
CREATE INDEX idx_pago_pedido ON dw_v2.hecho_pago (id_pedido);
