\set ON_ERROR_STOP on
DO $$
DECLARE a bigint; b bigint;
BEGIN
 IF (SELECT count(*) FROM information_schema.tables WHERE table_schema='oltp' AND table_type='BASE TABLE') <> 20 THEN RAISE EXCEPTION 'Número incorrecto de tablas OLTP'; END IF;
 SELECT count(*) INTO a FROM oltp.pedido; SELECT count(*) INTO b FROM dw_v2.hecho_pedido; IF a<>b THEN RAISE EXCEPTION 'Pedidos OLTP %, DW %',a,b; END IF;
 SELECT count(*) INTO a FROM oltp.linea_pedido; SELECT count(*) INTO b FROM dw_v2.hecho_linea_pedido; IF a<>b THEN RAISE EXCEPTION 'Líneas OLTP %, DW %',a,b; END IF;
 SELECT count(*) INTO a FROM oltp.pago; SELECT count(*) INTO b FROM dw_v2.hecho_pago; IF a<>b THEN RAISE EXCEPTION 'Pagos OLTP %, DW %',a,b; END IF;
 SELECT count(*) INTO a FROM oltp.unidad_fisica; SELECT count(*) INTO b FROM analytics_v2.inventario_ultimo_snapshot; IF a<>b THEN RAISE EXCEPTION 'Inventario OLTP %, DW %',a,b; END IF;
 IF (SELECT sum(monto) FROM oltp.pago WHERE estado='completado') IS DISTINCT FROM (SELECT sum(monto_reconocido) FROM dw_v2.hecho_pago) THEN RAISE EXCEPTION 'Cobros no concilian'; END IF;
 IF (SELECT count(*) FROM oltp.linea_pedido WHERE estado='cancelada') <> (SELECT sum(cantidad_cancelada) FROM dw_v2.hecho_linea_pedido) THEN RAISE EXCEPTION 'Cancelaciones no concilian'; END IF;
 IF EXISTS(SELECT 1 FROM oltp.pedido p JOIN oltp.suscripcion s ON s.id=p.suscripcion_id WHERE p.fecha_creacion<s.fecha_inicio OR (s.fecha_fin IS NOT NULL AND p.fecha_creacion>s.fecha_fin)) THEN RAISE EXCEPTION 'Pedido fuera de vigencia de suscripción'; END IF;
 IF EXISTS(SELECT 1 FROM oltp.linea_pedido a JOIN oltp.linea_pedido b ON a.id<b.id AND a.unidad_fisica_id=b.unidad_fisica_id AND daterange(a.fecha_inicio_uso,a.fecha_fin_uso,'[]') && daterange(b.fecha_inicio_uso,b.fecha_fin_uso,'[]') WHERE a.estado<>'cancelada' AND b.estado<>'cancelada') THEN RAISE EXCEPTION 'Alquileres simultáneos'; END IF;
END $$;
SELECT 'pedidos' indicador,(SELECT count(*) FROM oltp.pedido) oltp,(SELECT count(*) FROM dw_v2.hecho_pedido) dw
UNION ALL SELECT 'lineas',(SELECT count(*) FROM oltp.linea_pedido),(SELECT count(*) FROM dw_v2.hecho_linea_pedido)
UNION ALL SELECT 'pagos',(SELECT count(*) FROM oltp.pago),(SELECT count(*) FROM dw_v2.hecho_pago)
UNION ALL SELECT 'inventario corte',(SELECT count(*) FROM oltp.unidad_fisica),(SELECT count(*) FROM analytics_v2.inventario_ultimo_snapshot);
