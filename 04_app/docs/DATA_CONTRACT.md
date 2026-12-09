# Contrato de datos para integración

Este contrato describe una etapa anterior de integración. El repositorio warehouse está implementado para el DW sintético reconstruido; consulta `../ENTREGA_FINAL.md` y `../data_pipeline/docs/CIERRE_FUNCIONAL.md` para los contratos y limitaciones actuales. Los cambios con el resto del equipo siguen pendientes de coordinación.

| Conjunto lógico | Grano | Campos mínimos |
|---|---|---|
| Pedidos | un pedido | id, fecha, cliente anonimizado, modalidad, plan opcional, estado |
| Líneas | una línea de pedido | id, id de pedido, estilo, diseñador, talla, estado, indicador de talla de respaldo |
| Pagos | una transacción | id, cliente, pedido opcional, fecha, monto, moneda, concepto, estado y vínculo al reembolso |
| Inventario | unidad por fecha de captura | id unidad, estilo, diseñador, talla, centro, estado y fecha de snapshot |
| Clientes | un cliente | id anónimo, ciudad/estado y atributos analíticos autorizados |

Pedir definiciones de estados, fechas y zona horaria, tratamiento de pagos sin pedido y reembolsos, frecuencia/cobertura del ETL, relaciones y claves. No incluir contraseñas, tarjetas, direcciones exactas ni datos personales innecesarios. Mapear explícitamente al esquema final y validar contra SQL antes de habilitar warehouse. Agregar acceso PostgreSQL de solo lectura, TLS, límites y timeout tras recibir el esquema. No crear ni modificar el DW desde esta aplicación.

## Contrato del adaptador

`AnalyticsRepository` define `source_info()`, `options()`, `analytics(...)` y `explore(...)`. La API pide agregados y páginas; no pide descargar todas las tablas. `explore` recibe filtros validados, orden permitido, desplazamiento y límite, y devuelve una página más su conteo. La exportación está limitada a 10.000 filas. El adaptador PostgreSQL deberá parametrizar valores, usar listas permitidas para identificadores y resolver paginación y agregación en el servidor. Los campos de respuesta y los filtros incompatibles deben mantenerse equivalentes a demo; consultar `/docs` y las pruebas.

El resultado de indicadores debe informar `current_period_covered` y `previous_period.covered` según la cobertura real de la fuente; un intervalo desconocido no equivale a cero. `source_info()` debe proporcionar `coverage_start`, `as_of` e `inventory_snapshot` con la semántica acordada. El adaptador DW debe calcular estas marcas a partir de metadatos reales de carga y cobertura, no de valores demo.

## Acuerdos necesarios con el equipo

1. Esquema físico, claves y grano de hechos; diccionario de cada columna y catálogo de estados.
2. Reglas de inclusión y fechas efectivas de pedidos, pagos y reembolsos; relación de suscripciones, prendas y pagos.
3. Cobertura de historial para clientes nuevos, fecha y grano del snapshot, y marca real de última ejecución ETL.
4. Credenciales de una cuenta con permisos únicamente de lectura sobre vistas o tablas analíticas autorizadas, y URL TLS mediante el `.env` local privado.
5. Ejemplos de resultados validados en SQL para comparar ingresos, pedidos y clientes con la aplicación.

La URL y el modelo finales todavía no existen en este repositorio. `python -m scripts.validate_connection` solo comprueba conectividad y una lectura inocua, no certifica permisos ni habilita el modo warehouse. Exige TLS remoto y permite un servidor en localhost sin TLS si se configura así. Nunca publicar credenciales ni modificar el DW desde la app.
# Actualización de auditoría

Este documento conserva contratos históricos. El estado del repositorio warehouse, indicadores, filtros y pruebas actuales se encuentra en `../ENTREGA_FINAL.md` y `../data_pipeline/docs/CIERRE_FUNCIONAL.md`.
