# Plan de validación del Data Warehouse

Estado: preparado para ejecutar cuando el equipo entregue el esquema, los datos, las reglas y una cuenta de solo lectura. Los resultados de la tabla son valores de un conjunto pequeño de prueba, no cifras del DW de Neon. Las verificaciones automatizadas locales están en `tests/test_validation_scenarios.py`; el SQL real aún no se ha escrito ni ejecutado porque no se conocen las tablas físicas.

## Casos con resultados conocidos

| Caso | Datos de prueba | Resultado esperado | Qué demuestra |
|---|---|---|---|
| Pagos y líneas | Pedido 1: dos líneas y pago completado $100; pedido 2: una línea y pago $150 | $250 antes de reembolsos, 2 pedidos y 3 prendas | Las líneas no duplican los ingresos. |
| Reembolso y estado | En los pedidos anteriores, reembolso completado $20 y pago pendiente $90 | Ingreso neto $230; el pago pendiente no cuenta. | Solo transacciones completadas y reembolsos realizados. |
| Clientes y ticket | Los dos pedidos pertenecen a una misma persona | 1 cliente, 1 recurrente y ticket $115 | Se cuentan clientes distintos y se divide $230 entre 2 pedidos. |
| Captura de inventario | 4 unidades: 2 disponibles, 1 en limpieza y 1 retirada | 4 unidades, 2 disponibles, 50% de disponibilidad. | Es una captura; no una suma de días. |
| Filtro de producto | Las 3 líneas pertenecen al diseñador 01 | 2 pedidos, 3 prendas e ingresos/ticket N/A. | No hay asignación financiera validada por prenda. |
| Inventario vacío | Filtro por una talla sin unidades | 0 unidades y disponibilidad N/A. | No hay división para cero. |
| Cobertura | Consultar un período posterior al corte conocido | Indicadores temporales N/A; inventario conserva su captura. | No se confunde falta de cobertura con cero actividad. |
| Comparación | Período anterior cubierto con valor 0 | Variación N/A. | No se divide entre cero. |

## Pasos al recibir el DW

1. Acordar con Valentina y Bruno el grano, los estados válidos, la fecha de cada hecho, moneda, manejo de reembolsos, pedidos sin pagos y los filtros compatibles. Ver `DATA_CONTRACT.md`.
2. Obtener resultados esperados con consultas independientes de solo lectura aprobadas por el equipo. **No usar el mismo JOIN de la aplicación como única comprobación**: agregar pagos por transacción, pedidos por identificador distinto y líneas separadamente.
3. Para cada módulo registrar: fuente y fecha de carga real, consulta y parámetros sin credenciales, filtros, resultado SQL, resultado de la API, diferencia y explicación. Validar primero sin filtros y después con período, modalidad, plan, ubicación, diseñador y talla cuando correspondan.
4. Para el inventario seleccionar una sola fecha de snapshot y verificar qué estados forman el denominador operativo. No acumular snapshots entre fechas.
5. Revisar `/health`, `/ready`, conexión fallida, permisos del usuario lector, tiempos de respuesta, paginación y exportación. Revisar `EXPLAIN` con el equipo; no crear índices ni modificar el DW unilateralmente.
6. Registrar capturas y resultados realmente ejecutados. Los nombres físicos y las consultas SQL finales se completarán solo después de recibir el modelo; no se declaran optimizaciones inexistentes.

## Hoja de registro por indicador

```text
Indicador / módulo:
Fecha y versión de carga del DW:
Grano y campo temporal:
Filtros activos y compatibilidad:
SQL independiente (sin credenciales):
Resultado SQL / resultado API / diferencia:
Resultado: aprobado o incidencia; explicación:
Responsable y evidencia:
```
