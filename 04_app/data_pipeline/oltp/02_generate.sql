-- psql -v clientes=20 -v pedidos=60 -v corte=2026-12-01 -f ...
-- Solo para oltp recién creado. Una única transacción; no borra datos.
BEGIN;
DO $$ BEGIN IF EXISTS (SELECT 1 FROM oltp.cliente) THEN RAISE EXCEPTION 'OLTP no vacío: se cancela generación'; END IF; END $$;
CREATE TEMP TABLE parametros AS SELECT :clientes::integer clientes, :pedidos::integer pedidos, :'corte'::date corte;
DO $$ BEGIN IF EXISTS (SELECT 1 FROM parametros WHERE clientes<1 OR pedidos<1 OR corte<'2024-02-01'::date OR corte>CURRENT_DATE) THEN RAISE EXCEPTION 'Parámetros o corte inválidos'; END IF; END $$;
INSERT INTO oltp.cliente(id,nombre,correo_electronico,credenciales_hash,fecha_registro)
SELECT n,'Cliente sintético '||n,'cliente'||n||'@example.test','NO_ES_UNA_CREDENCIAL_REAL','2024-01-01 UTC'::timestamptz FROM parametros,generate_series(1,clientes) n;
INSERT INTO oltp.direccion(id,cliente_id,linea_1,ciudad,estado,codigo_postal,es_principal)
SELECT id,id,'Dirección ficticia '||id,CASE id%3 WHEN 0 THEN 'Boston' WHEN 1 THEN 'Chicago' ELSE 'Austin' END,CASE id%3 WHEN 0 THEN 'MA' WHEN 1 THEN 'IL' ELSE 'TX' END,lpad((10000+id%90000)::text,5,'0'),true FROM oltp.cliente;
INSERT INTO oltp.metodo_pago(id,cliente_id,tipo,ultimos_cuatro,token_pasarela,es_principal)
SELECT id,id,'tarjeta',lpad((id%10000)::text,4,'0'),'token_prueba_'||id,true FROM oltp.cliente;
INSERT INTO oltp.plan_suscripcion(id,nombre,envios_por_mes,prendas_por_envio,precio_mensual,acceso_closet) VALUES (1,'Plan 1',1,4,89,'estándar'),(2,'Plan 2',2,5,129,'ampliado'),(3,'Plan 3',3,6,169,'ampliado');
INSERT INTO oltp.suscripcion(id,cliente_id,plan_id,estado,fecha_inicio) SELECT id,id,1+id%3,'activa','2024-01-01 UTC' FROM oltp.cliente WHERE id%2=0;
INSERT INTO oltp.disenador(id,nombre) SELECT n,'Diseñador ficticio '||n FROM parametros,generate_series(1,CASE WHEN clientes>=100 THEN 30 ELSE 6 END) n;
INSERT INTO oltp.categoria(id,nombre) SELECT n,'Categoría '||n FROM parametros,generate_series(1,CASE WHEN clientes>=100 THEN 16 ELSE 4 END) n;
INSERT INTO oltp.estilo(id,disenador_id,nombre,precio_compra_referencia) SELECT n,1+(n-1)%(SELECT count(*) FROM oltp.disenador),'Estilo '||n,100+n FROM parametros,generate_series(1,CASE WHEN clientes>=100 THEN 150 ELSE 24 END) n;
INSERT INTO oltp.estilo_categoria SELECT id,1+(id-1)%(SELECT count(*) FROM oltp.categoria) FROM oltp.estilo;
INSERT INTO oltp.estilo_categoria SELECT id,1+id%(SELECT count(*) FROM oltp.categoria) FROM oltp.estilo WHERE id%3=0;
INSERT INTO oltp.talla(id,estilo_id,nombre_talla) SELECT n,1+(n-1)/4,(ARRAY['XS','S','M','L'])[1+(n-1)%4] FROM generate_series(1,(SELECT count(*)*4 FROM oltp.estilo)) n;
INSERT INTO oltp.centro_cumplimiento(id,nombre,ubicacion) SELECT n,'Centro '||n,'Ciudad ficticia '||n FROM parametros,generate_series(1,CASE WHEN clientes>=100 THEN 5 ELSE 3 END) n;
INSERT INTO oltp.unidad_fisica(id,talla_id,centro_cumplimiento_id,estado,codigo_barras)
SELECT n,1+(n-1)%(SELECT count(*) FROM oltp.talla),1+(n-1)%(SELECT count(*) FROM oltp.centro_cumplimiento),CASE n%10 WHEN 0 THEN 'limpieza' WHEN 2 THEN 'retirada' ELSE 'disponible' END,'TEST-'||n FROM parametros,generate_series(1,CASE WHEN clientes>=100 THEN 2000 ELSE 192 END) n;
INSERT INTO oltp.pedido(id,cliente_id,suscripcion_id,tipo_pedido,direccion_envio_id,fecha_creacion)
SELECT n,cliente,CASE WHEN n%6=2 AND cliente%2=0 THEN cliente END,
 CASE WHEN n%6=2 AND cliente%2=0 THEN 'suscripcion' WHEN n%4=0 THEN 'compra' ELSE 'alquiler_unico' END,
 cliente,('2024-01-02'::date+((n*7)%((corte-'2024-01-02'::date)+1)))::timestamp AT TIME ZONE 'UTC'
FROM parametros,generate_series(1,pedidos) n
CROSS JOIN LATERAL (SELECT CASE WHEN n<=clientes/5 THEN n ELSE 1+clientes/5+(n-clientes/5-1)%greatest(1,clientes*4/5-clientes/5) END cliente) x;
INSERT INTO oltp.paquete(id,pedido_id,transportista,numero_seguimiento,tipo) SELECT id,id,'Ficticio','ENVIO-'||id,'envio' FROM oltp.pedido;
INSERT INTO oltp.linea_pedido(id,pedido_id,talla_id,fecha_inicio_uso,fecha_fin_uso,es_talla_respaldo,estado)
SELECT (p.id-1)*2+k,p.id,1+((p.id*2+k)%(SELECT count(*) FROM oltp.talla)),CASE WHEN p.tipo_pedido<>'compra' AND p.fecha_creacion::date+17<=(SELECT corte FROM parametros) THEN p.fecha_creacion::date + ((14-(p.fecha_creacion::date-DATE '2024-01-01')%14)%14) END,
 CASE WHEN p.tipo_pedido<>'compra' AND p.fecha_creacion::date+17<=(SELECT corte FROM parametros) THEN p.fecha_creacion::date + ((14-(p.fecha_creacion::date-DATE '2024-01-01')%14)%14)+4 END,
 k=2 AND p.id%5=0,CASE WHEN p.id%11=0 THEN 'cancelada' ELSE 'pendiente' END FROM oltp.pedido p CROSS JOIN generate_series(1,2) k;
INSERT INTO oltp.pago(id,pedido_id,cliente_id,metodo_pago_id,monto,concepto,estado,referencia_pasarela,fecha_pago)
SELECT id,id,cliente_id,cliente_id,100.00,CASE tipo_pedido WHEN 'compra' THEN 'compra' WHEN 'suscripcion' THEN 'mensualidad' ELSE 'alquiler' END,
 CASE WHEN id%17=0 THEN 'fallido' WHEN id%13=0 THEN 'pendiente' ELSE 'completado' END,'PAGO-TEST-'||id,fecha_creacion FROM oltp.pedido;
-- Compras completadas consumen una unidad, que ya no participa en alquileres.
WITH lineas AS (
 SELECT l.id,l.talla_id,row_number() OVER(PARTITION BY l.talla_id ORDER BY l.id) rn
 FROM oltp.linea_pedido l JOIN oltp.pedido p ON p.id=l.pedido_id JOIN oltp.pago pago ON pago.pedido_id=p.id
 WHERE p.tipo_pedido='compra' AND pago.estado='completado' AND l.estado<>'cancelada'
), unidades AS (
 SELECT id,talla_id,row_number() OVER(PARTITION BY talla_id ORDER BY id) rn FROM oltp.unidad_fisica WHERE estado='disponible'
)
UPDATE oltp.linea_pedido l SET unidad_fisica_id=u.id,estado='enviada',paquete_envio_id=l.pedido_id
FROM lineas x JOIN unidades u ON u.talla_id=x.talla_id AND u.rn=x.rn WHERE l.id=x.id;
UPDATE oltp.unidad_fisica SET estado='vendida' WHERE id IN (SELECT unidad_fisica_id FROM oltp.linea_pedido WHERE estado='enviada' AND unidad_fisica_id IS NOT NULL);
-- Alquileres solo en inicio de bloques de 14 días: uso máximo de 5 días,
-- recepción hasta 3 días después y limpieza 1 día. Se puede reutilizar una
-- unidad en otro bloque sin solapamiento; no se asignan vendidas ni retiradas.
WITH lineas AS (
 SELECT l.id,l.talla_id,row_number() OVER(PARTITION BY l.talla_id,l.fecha_inicio_uso ORDER BY l.id) rn
 FROM oltp.linea_pedido l JOIN oltp.pedido p ON p.id=l.pedido_id CROSS JOIN parametros x
 WHERE p.tipo_pedido<>'compra' AND l.estado<>'cancelada' AND l.fecha_fin_uso <= x.corte-5
 AND (l.fecha_inicio_uso - DATE '2024-01-01') % 14 = 0
), unidades AS (
 SELECT id,talla_id,row_number() OVER(PARTITION BY talla_id ORDER BY id) rn
 FROM oltp.unidad_fisica WHERE estado='disponible'
)
UPDATE oltp.linea_pedido l SET unidad_fisica_id=u.id,estado='devuelta',paquete_envio_id=l.pedido_id
FROM lineas x JOIN unidades u ON u.talla_id=x.talla_id AND u.rn=x.rn WHERE l.id=x.id;
-- Paquete de devolución y recepción posteriores al fin de uso, dentro del corte.
INSERT INTO oltp.paquete(id,pedido_id,transportista,numero_seguimiento,tipo)
SELECT (SELECT max(id) FROM oltp.pedido)+p.id,p.id,'Ficticio','DEVOLUCION-'||p.id,'devolucion'
FROM oltp.pedido p WHERE EXISTS (SELECT 1 FROM oltp.linea_pedido l WHERE l.pedido_id=p.id AND l.estado='devuelta');
INSERT INTO oltp.devolucion(pedido_id,linea_pedido_id,paquete_id,fecha_recepcion,cargos_retraso)
SELECT l.pedido_id,l.id,(SELECT max(id) FROM oltp.pedido)+l.pedido_id,
 (l.fecha_fin_uso+CASE WHEN l.id%5=0 THEN 3 ELSE 1 END)::timestamp AT TIME ZONE 'UTC',
 CASE WHEN l.id%5=0 THEN 15 ELSE 0 END FROM oltp.linea_pedido l WHERE l.estado='devuelta';
INSERT INTO oltp.limpieza_inspeccion(unidad_fisica_id,fecha_entrada,fecha_salida,estado_resultado)
SELECT l.unidad_fisica_id,d.fecha_recepcion,d.fecha_recepcion+interval '1 day','apta'
FROM oltp.devolucion d JOIN oltp.linea_pedido l ON l.id=d.linea_pedido_id;
INSERT INTO oltp.limpieza_inspeccion(unidad_fisica_id,fecha_entrada)
SELECT u.id,x.corte::timestamp AT TIME ZONE 'UTC' FROM oltp.unidad_fisica u CROSS JOIN parametros x WHERE u.estado='limpieza';
-- Mensualidades independientes y cargos por retraso reconocibles sin atribuirlos a prendas.
SELECT setval(pg_get_serial_sequence('oltp.pago','id'),(SELECT max(id) FROM oltp.pago),true);
INSERT INTO oltp.pago(pedido_id,cliente_id,metodo_pago_id,monto,concepto,estado,referencia_pasarela,fecha_pago)
SELECT NULL,s.cliente_id,s.cliente_id,89.00,'mensualidad','completado','MENSUALIDAD-TEST-'||s.id,'2024-02-01 UTC'
FROM oltp.suscripcion s WHERE s.id%10=0;
INSERT INTO oltp.pago(pedido_id,cliente_id,metodo_pago_id,monto,concepto,estado,referencia_pasarela,fecha_pago)
SELECT p.id,p.cliente_id,p.cliente_id,d.cargos_retraso,'cargo_retraso','completado','CARGO-TEST-'||d.id,d.fecha_recepcion
FROM oltp.devolucion d JOIN oltp.pedido p ON p.id=d.pedido_id WHERE d.cargos_retraso>0;
-- Ajustar secuencias después de insertar identificadores explícitos.
DO $$ DECLARE t text; seq text; maxid bigint; BEGIN
 FOR t IN SELECT table_name FROM information_schema.columns WHERE table_schema='oltp' AND column_name='id' LOOP
  seq:=pg_get_serial_sequence(format('oltp.%I',t),'id'); EXECUTE format('SELECT max(id) FROM oltp.%I',t) INTO maxid;
  IF maxid IS NOT NULL THEN PERFORM setval(seq,maxid,true); END IF;
 END LOOP;
END $$;
COMMIT;
