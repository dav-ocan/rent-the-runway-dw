-- Datos sintéticos mínimos insertados en staging de una base de pruebas aislada.
INSERT INTO staging_v2.dim_tiempo VALUES
 ('2026-01-01',1,4,'Jueves',1,2026,1,'Enero',1,2026),
 ('2026-01-02',2,5,'Viernes',1,2026,1,'Enero',1,2026),
 ('2026-01-03',3,6,'Sábado',1,2026,1,'Enero',1,2026);
INSERT INTO staging_v2.dim_cliente VALUES (1,'cliente-demo-001','2025-01-01');
INSERT INTO staging_v2.dim_prenda VALUES (1,'M',10,'Vestido',20,'Diseñador demo',100);
INSERT INTO staging_v2.dim_categoria VALUES (1,'Categoría A'),(2,'Categoría B');
INSERT INTO staging_v2.puente_estilo_categoria VALUES (10,1),(10,2);
INSERT INTO staging_v2.dim_centro VALUES (1,'Centro demo','Ciudad demo');
INSERT INTO staging_v2.dim_geografia VALUES ('geo-demo','00000','Ciudad demo','Estado demo');
INSERT INTO staging_v2.dim_plan VALUES (1,'Plan demo',1,2,89,'Sí');
INSERT INTO staging_v2.dim_tipo_pedido VALUES ('demo');
INSERT INTO staging_v2.hecho_pedido VALUES (101,'2026-01-01',1,'demo',1,'geo-demo',1);
INSERT INTO staging_v2.hecho_linea_pedido VALUES
 (1,101,'2026-01-01',1,1,1,'válida','2026-01-01','2026-01-02',false,1,1,0,2),
 (2,101,'2026-01-01',1,1,2,'válida','2026-01-01','2026-01-02',true,1,1,0,2),
 (3,101,'2026-01-01',1,NULL,NULL,'cancelada',NULL,NULL,false,1,0,1,NULL);
-- Los importes reconocidos permanecen NULL hasta acordar la semántica de origen.
INSERT INTO staging_v2.hecho_pago VALUES
 (1,101,1,'2026-01-01','demo','demo',100,NULL,'USD'),
 (2,101,1,'2026-01-01','demo','demo',100,NULL,'USD');
INSERT INTO staging_v2.hecho_inventario VALUES
 ('2026-01-01',1,1,1,'demo',1),('2026-01-02',1,1,1,'demo',1),('2026-01-03',1,1,1,'demo',1);
