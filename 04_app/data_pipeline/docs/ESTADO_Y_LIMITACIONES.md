# Implementación y resultados

**Nota histórica:** este documento describe el estado de la ejecución anterior de desarrollo. Las ampliaciones y resultados posteriores constan en [FASE_FINAL_AVANCE.md](FASE_FINAL_AVANCE.md).

## Procedencia y decisiones

El diccionario de `INFORME1 BASE.pdf`, páginas 12–20, describe 20 tablas y sus columnas. El esquema `oltp` es una reconstrucción para pruebas, no el DDL original de Bruno. Se añadieron FKs compuestas para asegurar cliente de dirección, suscripción y pago; pedido de paquete/línea/devolución; y talla de unidad. Se agregaron índices de fecha y relación, unicidad de una suscripción activa y restricciones de valores. Los estados y modalidades son propuestas explícitas porque el diccionario no enumera todos los valores. No se ha demostrado que sean los enums reales del primer parcial.

El generador es determinista por fórmulas, no utiliza Faker ni semilla, y sus parámetros son cantidad de clientes, pedidos y fecha de corte. Crea un escenario base con 24 estilos, 72 tallas, 144 unidades, tres centros, dos líneas por pedido y pagos de importe de prueba. Solo usa direcciones, tokens y nombres ficticios. Una gran parte de las líneas queda sin asignar; las tablas limpieza, devolución, historial y crédito existen pero el generador aún no las puebla. Faltan escenarios de devoluciones, reembolsos como eventos inequívocos, pagos independientes, asignaciones, secuencias completas de inventario y clientes sin pedidos en el perfil grande. No se debe usar este conjunto como demostración completa del negocio.

## ETL disponible

El ETL usa una única base con `oltp`, `staging_v2`, `dw_v2` y `analytics_v2`. Antes de publicar verifica vigencia de suscripciones y solapamientos de asignaciones con fechas completas. Vacía exclusivamente staging de este proyecto dentro de la misma transacción, extrae de OLTP, normaliza geografía con minúsculas y espacios extremos, construye fechas en UTC, carga dimensiones y hechos y llama `staging_v2.cargar_lote()`. Un error revierte la transacción. La carga no elimina hechos ausentes del origen; no está definida una política de borrados. El corte de inventario representa el estado sintético actual, no reconstruye historia. Repetir el corte actualiza unidades presentes pero no elimina unidades desaparecidas: se requiere una política de corte completo antes de emplearlo como inventario real.

Se marca `monto_reconocido` solo para estado de prueba `completado` como cobro bruto en USD. Los otros estados permanecen NULL; esto no es ingreso neto ni representa reembolsos. La línea asignada se identifica por unidad no nula; la fecha de uso se calcula de forma inclusiva. Las compras no tienen días de alquiler. El centro actual de una unidad no prueba su centro histórico. El código `CLI-<id>` es un seudónimo fácilmente relacionable con el ID y sirve solo para la fixture, no para proteger identidad real.

## Pruebas ejecutadas

PostgreSQL 17, instancia temporal independiente, corte 2026-12-01. Con la versión final del perfil pequeño, se crearon 20 tablas, se generaron 20 clientes y 60 pedidos, se ejecutó el ETL dos veces y `tests/conciliacion.sql` finalizó sin error:

| Indicador | OLTP | DW |
|---|---:|---:|
| Pedidos | 60 | 60 |
| Líneas | 120 | 120 |
| Pagos | 60 | 60 |
| Unidades en último corte | 144 | 144 |

Los pedidos comprendían 40 alquileres, 10 compras y 10 suscripciones. Los pagos incluían 53 completados por 5.300, 3 fallidos y 4 pendientes. La conciliación también comparó suma de cobros completados y cancelaciones, y comprobó reglas de vigencia y solapamiento de líneas con fechas informadas. La ausencia de solapamientos es poco exigente con esta fixture porque no hay unidades asignadas. La carga repetida conservó esos conteos. En una ejecución previa de volumen mayor, antes de las últimas correcciones del generador, se conciliaron 8.000 pedidos, 16.000 líneas, 8.000 pagos y 144 unidades; no se atribuye esa ejecución a la versión final.

No se probaron recuperación tras fallo del ETL nuevo, conciliación por dimensión y mes, reembolsos, controles contra un OLTP oficial ni auditoría persistente de fallos. Los SQL del DW se habían probado en una sesión anterior con reversión de referencia inválida; no equivale a validar este pipeline completo. No se ejecutó EXPLAIN ANALYZE, no hay adaptador de FastAPI y no se han probado endpoints ni interfaz con este DW. No hay KTR/KJB nuevo verificado. Los controles OLTP pendientes incluyen coherencia de tipo de paquete y devolución, prevención transaccional de solapamientos y validaciones de cambios de estado.

## Próximos pasos y evidencias

Ampliar el generador con escenarios coherentes y pruebas negativas; validar un snapshot completo y política de borrados; completar auditoría independiente de fallos y conciliaciones por período, estado y concepto; validar consultas y luego adaptar `WarehouseRepository`, sin recurrir a demo. Para el informe capturar en pgAdmin tablas OLTP, consulta de conteos y resultados de conciliación de una ejecución reproducida; en VS Code capturar extracción y carga; en la aplicación indicar modo demo hasta conectar y validar warehouse. Capturar Pentaho solo si se ejecuta realmente y ocultar credenciales. Reconocer el DW original de Valentina y describir la reconstrucción como trabajo posterior, sin atribuirlo a Bruno.
