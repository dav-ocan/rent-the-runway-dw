DO $$
BEGIN
 IF (SELECT count(*) FROM dw_v2.hecho_pedido) <> 1 THEN RAISE EXCEPTION 'Grano de pedidos incorrecto'; END IF;
 IF (SELECT count(*) FROM dw_v2.hecho_linea_pedido) <> 3 THEN RAISE EXCEPTION 'Grano de líneas incorrecto'; END IF;
 IF (SELECT sum(monto_original) FROM dw_v2.hecho_pago) <> 200 THEN RAISE EXCEPTION 'Pagos repetidos no suman 200'; END IF;
 IF (SELECT count(*) FROM dw_v2.hecho_linea_pedido l JOIN dw_v2.dim_prenda p ON p.id_talla=l.id_talla WHERE EXISTS (SELECT 1 FROM dw_v2.puente_estilo_categoria pc WHERE pc.id_estilo=p.id_estilo AND pc.id_categoria IN (1,2))) <> 3 THEN RAISE EXCEPTION 'Duplicación por categorías'; END IF;
 IF (SELECT count(*) FROM analytics_v2.inventario_ultimo_snapshot) <> 1 THEN RAISE EXCEPTION 'Snapshot incorrecto'; END IF;
 IF (SELECT sum(unidades_solicitadas) FROM analytics_v2.hecho_alquiler) <> 3 THEN RAISE EXCEPTION 'Demanda incorrecta'; END IF;
 IF (SELECT sum(unidades_canceladas) FROM analytics_v2.hecho_alquiler) <> 1 THEN RAISE EXCEPTION 'Cancelaciones incorrectas'; END IF;
END $$;
