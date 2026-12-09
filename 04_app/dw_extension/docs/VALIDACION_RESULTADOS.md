# Validación ejecutada

Se creó un clúster PostgreSQL 17 temporal independiente y se ejecutaron los scripts 01–06 sobre su base `postgres`, no sobre las bases del equipo. Se cargó una fixture sintética directamente en staging, se invocó dos veces el procedimiento y se ejecutó `tests/verificar.sql`; terminó correctamente con resultado `DO`. La fixture contiene un pedido, tres líneas, dos pagos diferentes de 100, una unidad en tres snapshots y un estilo con dos categorías.

Las aserciones comprobaron: un pedido, tres líneas, pagos por 200, tres líneas al filtrar ambas categorías con EXISTS, una unidad en el último snapshot, tres solicitudes y una cancelación. Repetir la carga no alteró esos conteos. La prueba `tests/fallo_atomico.sql` terminó `BEGIN`, `INSERT 0 1`, `DO`, `ROLLBACK`: introdujo una referencia inexistente, comprobó el fallo y que no quedaran registros de éxito o hecho inválido dentro de la prueba.

Las claves primarias y foráneas están definidas en el SQL y PostgreSQL las aplica a los datos insertados; esta prueba no demuestra exhaustivamente todas las combinaciones. No se realizó conciliación con OLTP real, verificación de ingresos, reglas de reembolso, fechas de negocio, permisos finales ni prueba integral de la aplicación conectada a V2. No se calculó disponibilidad por estado. El importe 200 es suma de pagos sintéticos originales, no ingreso reconocido.
