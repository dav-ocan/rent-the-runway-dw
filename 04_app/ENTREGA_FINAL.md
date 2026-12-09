# Rent the Runway Analytics Edition — entrega académica

**Estado al 8 de diciembre de 2026.** La cadena implementada utiliza datos sintéticos generados en un OLTP reconstruido: PostgreSQL OLTP → ETL SQL → staging → DW V2 → FastAPI → dashboards. No son cifras reales de Rent the Runway. La aplicación está configurada en modo warehouse para la base local dedicada `rtr_cierre_v2`.

## Modelo y procedencia

El modelo original de Valentina contiene seis dimensiones y un hecho agregado de alquiler; se conserva sin sobrescribir. La reconstrucción del OLTP se basó en el diccionario de 20 tablas del informe del primer parcial y no es el DDL original de Bruno. La ampliación posterior forma una constelación de hechos con dimensiones compartidas: pedidos (un pedido), líneas (una línea), pagos (una transacción) e inventario (una unidad por fecha de captura). El DW tiene nueve tablas dimensionales/puente, cuatro hechos, auditoría, trece tablas de staging y tres vistas. Véase [modelo V2](dw_extension/docs/MODELO_DIMENSIONAL_V2.md), [DDL OLTP](data_pipeline/oltp/01_schema.sql) y [DDL DW](dw_extension/sql/03_facts.sql). El diseño contiene estrellas relacionadas; confirmar con la docente la presentación de la constelación frente a la terminología estrella/copo de la rúbrica.

## Cifras conciliadas

| Indicador | OLTP | DW |
|---|---:|---:|
| Pedidos | 8.000 | 8.000 |
| Líneas solicitadas | 16.000 | 16.000 |
| Pagos | 10.492 | 10.492 |
| Líneas asignadas | 9.809 | 9.809 |
| Líneas canceladas | 1.454 | 1.454 |
| Clientes recurrentes | 600 | 600 |
| Unidades en último corte | 2.000 | 2.000 |
| Unidades disponibles | 1.333 | 1.333 |
| Cobros completados | USD 739.880 | USD 739.880 |
| Ticket de pedidos creados y pagados en el período | USD 100,6305066 | USD 100,6305066 |

El período es 1-ene-2024 a 1-dic-2026; inventario es una única captura al 1-dic-2026. El ticket excluye pagos sin pedido y utiliza el período tanto para pedido como para pago. Las solicitudes incluyen cancelaciones y tallas de respaldo. Hay 1.000 clientes registrados, de ellos 800 con pedidos, 200 sin pedidos y 600 recurrentes. En el OLTP `credito_cuenta` y `pago_historial` están vacías. Los recuentos por tabla constan en [conteos](docs/evidencias_auditoria/conteos.txt); [consultas independientes](data_pipeline/tests/auditoria_consultas.sql) y [conciliación detallada](data_pipeline/tests/conciliacion_detallada.sql).

## Matriz de rúbrica grupal

| Criterio y puntos máximos | Requisito específico | Implementación / SQL | Evidencia y estado | Limitación |
|---|---|---|---|---|
| Diseño dimensional, 15 | Grano, hechos, dimensiones, jerarquías y justificación | [Modelo](dw_extension/docs/MODELO_DIMENSIONAL_V2.md), [DDL](dw_extension/sql/02_dimensions.sql) | Granos y relaciones documentados; implementación consultada | Constelación de estrellas compartidas; confirmar aceptación de esta representación con la docente. SCD 1 no conserva historia de atributos. |
| ETL, 15 | Extracción OLTP, limpieza, transformación, carga e historia | [ETL](data_pipeline/etl/01_cargar.sql), [cargador](dw_extension/sql/06_staging_etl.sql) | Extracción desde tablas físicas, staging, dos cargas y conciliaciones; script reproducible | Un solo snapshot de inventario; auditoría de fallo persistente y política de eliminaciones pendientes. No existe job Pentaho validado. |
| Implementación física, 12 | Tablas pobladas, volumen y claves | [DDL](dw_extension/sql/03_facts.sql), [conteos](docs/evidencias_auditoria/conteos.txt) | 41/41 claves foráneas validadas en origen y restauración; cuatro hechos poblados | Dos tablas OLTP vacías; reglas/estados son reconstrucción y no enums originales confirmados. |
| Aplicación consumidora, 18 | Consultas SQL, KPIs, filtros y visualización | [Repositorio](app/repositories/warehouse.py), [consultas representativas](data_pipeline/tests/auditoria_optimizacion.sql) | Cuatro dashboards y explorador probados; capturas y planes disponibles | No hay ingresos netos ni atribución financiera por producto; no se han probado todas las combinaciones de filtros o dispositivos. |

Esta matriz enumera evidencias y pendientes; **no asigna una nota**. La evaluación individual de la rúbrica se distribuye en informe (14 puntos), coevaluación (16) y presentación oral (10). Los borradores individuales se conservan por separado y no forman parte del repositorio.

## ETL y validación

El [generador](data_pipeline/oltp/02_generate.sql) usa datos ficticios y respeta intervalos para reutilizar prendas; los estados de retirada son condiciones iniciales sin evento histórico. El [ETL](data_pipeline/etl/01_cargar.sql) valida reglas, extrae OLTP, transforma en UTC y carga el staging y los hechos en una transacción. Las cargas repetidas fueron conciliadas; no se borran hechos ausentes de una extracción posterior. Los pagos se agregan por separado de líneas, y la categoría se filtra mediante `EXISTS` para no multiplicar cantidades. No se reconstruye el histórico previo del inventario.

## Aplicación y pruebas

Executive Overview presenta cobros completados, pedidos, clientes, demanda, disponibilidad y ticket; Commercial agrega modalidades, diseñadores, estilos, talla, categorías y tasas; Customer muestra clientes frecuentes, primer pedido observado y geografía; Inventory muestra el snapshot y estados. Explorer admite consulta, filtros, paginación y CSV; Methodology explica la fuente. Los filtros de producto dejan cobros y ticket como N/A. Las barras de categorías pueden solaparse y no se deben sumar como una partición.

La auditoría visual actual comprobó las seis secciones, comparación anual, período sin datos, categoría, paginación, CSV y ancho móvil de 390 px; no detectó errores inesperados en esa ejecución. Un período vacío produjo 0 pedidos y ticket N/A. Se probó una conexión fallida: 503 sin fallback demo. La prueba anterior dio 18 pruebas demo y una de integración warehouse aprobadas; la verificación contra la restauración devolvió HTTP 200 en los cuatro endpoints. Capturas reales en [evidencias](docs/evidencias_auditoria/) y guía de [capturas](docs/CAPTURAS_ENTREGA.md).

## Optimización

Se ejecutaron consultas representativas del repositorio con `EXPLAIN (ANALYZE, BUFFERS)` en el conjunto actual, no necesariamente idénticas a la cadena SQL completa construida por el repositorio. [SQL](data_pipeline/tests/auditoria_optimizacion.sql), [planes completos](docs/evidencias_auditoria/planes_sql.txt): pedidos/clientes de 2025, 2,452 ms con `idx_pedido_fecha`; cobros mensuales, 13,154 ms con `idx_pago_fecha` y agregado; demanda por diseñador, 16,065 ms con Hash Join, agregado y escaneo secuencial de 16.000 líneas. Mediciones puntuales; no se afirma mejora porcentual ni se crearon índices adicionales sin necesidad demostrada.

## Pentaho

Se localizaron Spoon, Pan, Kitchen y JDBC PostgreSQL 42.2.23. Kitchen informó versión 9.4.0.0-343 con JDK 21, pero la invocación de versión intentó continuar sin job y mostró que no pudo cargarlo; se interrumpió. No hay KJB/KTR nuevo ejecutado ni se presenta Pentaho como implementado. Se entrega el pipeline SQL funcional como proyecto de transformación. Confirmar con la docente si ese formato satisface el archivo de proyecto de transformación.

## Inicio y detención

En Git Bash:

```bash
cd "RUTA_DEL_REPOSITORIO/04_app"
powershell.exe -NoProfile -ExecutionPolicy Bypass -File ./data_pipeline/scripts/start_project.ps1
```

Abrir http://127.0.0.1:18801. Se verificó el reinicio desde PostgreSQL detenido. Para apagar ordenadamente, en otra terminal ejecuta `powershell.exe -NoProfile -ExecutionPolicy Bypass -File ./data_pipeline/scripts/stop_project.ps1`, y luego Ctrl+C en la terminal de FastAPI. Se corrigió el log de PostgreSQL para que quede fuera de su directorio de datos; antes, durante una recuperación, Windows había bloqueado el archivo. No se cambió la política de ejecución global. El script depende de rutas locales, PostgreSQL 17 y la `.venv`; estas rutas deben adaptarse en otra computadora.

## Respaldo y restauración

Se creó un respaldo lógico `rtr_cierre_v2.dump` y copias de código en una carpeta privada fuera del repositorio. El zip no contiene `.env`, `.venv` ni las credenciales actuales. La restauración con `pg_restore --single-transaction --no-owner --no-acl` en la nueva base `rtr_restauracion_auditoria` pasó conciliaciones, 41/41 FK y cuatro endpoints tras otorgar permisos de lectura en esa base. No se eliminó la base original. La restauración en otra computadora no se ha probado.

Con PostgreSQL en ejecución, desde Git Bash con `pg_dump`, `createdb` y `pg_restore` en PATH, usar un nombre nuevo y la contraseña administrativa privada cuando sea solicitada:

```bash
pg_dump -h 127.0.0.1 -p 19547 -U postgres -Fc --no-owner --no-acl -f respaldo_rtr.dump rtr_cierre_v2
createdb -h 127.0.0.1 -p 19547 -U postgres rtr_recuperacion_nueva
pg_restore -h 127.0.0.1 -p 19547 -U postgres -d rtr_recuperacion_nueva --no-owner --no-acl --exit-on-error --single-transaction respaldo_rtr.dump
```

Si `createdb` indica que el nombre existe, detenerse y elegir otro; nunca restaurar encima de una base existente del equipo. Los permisos y contraseñas de roles no van en el dump: configurar roles y permisos por separado para la copia. Las credenciales y `.env` son privados y no se entregan.

## Inventario y entrega a Saskia

- A. OLTP: `data_pipeline/oltp/` y [reconstrucción](data_pipeline/docs/CIERRE_FUNCIONAL.md).
- B. DW: `dw_extension/sql/`, [modelo](dw_extension/docs/MODELO_DIMENSIONAL_V2.md), auditoría y decisiones.
- C. ETL: `data_pipeline/etl/`, pruebas SQL, conciliaciones y resultados de esta auditoría.
- D. Aplicación: `app/`, `requirements*.txt`, documentación, pruebas y capturas; `.env.example` sin credenciales.
- El índice de capturas está en [CAPTURAS_ENTREGA](docs/CAPTURAS_ENTREGA.md). Los informes individuales son privados y no se incluyen.

No incluir `.env`, `.venv`, clúster físico PostgreSQL, contraseñas, logs privados ni copias innecesarias. La implementación se publicó en `david-app` mediante los commits `61e5380`, `3bc6472` y `898ecc7`; la integración en `main` se gestiona mediante revisión del Pull Request. Conservar `04_app/data_pipeline` y `04_app/dw_extension` hasta acordar con el equipo su incorporación; no reemplazar `02_data_warehouse` ni `03_etl` unilateralmente.
