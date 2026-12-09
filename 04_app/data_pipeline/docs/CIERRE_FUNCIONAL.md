# Cierre funcional: ejecución sintética y limitaciones

**Actualización de auditoría:** la restauración, la revisión visual y la corrección posterior del arranque están documentadas en `04_app/ENTREGA_FINAL.md`; las menciones a respaldo pendiente y a la ruta anterior del log en este archivo reflejan el estado anterior.

## Diagnóstico y corrección del generador

Las 85 asignaciones del conjunto anterior procedían del generador: solo había 144 unidades, se elegían únicamente unidades disponibles y cada unidad se utilizaba como máximo una vez en todo el histórico. El OLTP y el DW coincidían; no se cambió la definición de asignación. Se conservaron las bases anteriores y se generó una nueva, `rtr_cierre_v2`, en la instancia dedicada.

El nuevo perfil genera 30 diseñadores, 150 estilos, 600 tallas y 2000 unidades. Las asignaciones de alquiler se realizan por talla en bloques separados de 14 días, con uso de hasta cinco días, devolución y limpieza dentro del bloque; se reutilizan unidades entre bloques. Las compras asignadas usan unidades distintas que quedan vendidas y no entran en alquileres. Hay registros de limpieza abierta para unidades en limpieza. Una comprobación encontró cero limpiezas solapadas con el siguiente alquiler; 667 unidades distintas intervienen en 9809 asignaciones. Hay 200 clientes sin pedidos, 200 con uno y 600 recurrentes. Los estados de retirada son condiciones sintéticas iniciales sin eventos de retiro; todavía faltan escenarios históricos y el generador es una simplificación académica.

## Conciliación y métricas

En PostgreSQL 17, dos cargas ETL y `conciliacion_detallada.sql` dieron 8000 pedidos, 16000 líneas, 10492 pagos, 2000 unidades, 9809 asignaciones, 1454 cancelaciones, 1600 respaldos, 1333 disponibles y 739880,00 de cobros completados. Los valores coinciden entre OLTP y DW, así como las agrupaciones comprobadas por mes, modalidad, pago por estado/concepto, diseñador/estilo y centro/estado. No representan resultados reales de Rent the Runway. No se ha demostrado conciliación de reembolsos.

## Aplicación

`WarehouseRepository` consulta `dw_v2` y `analytics_v2` con SQL parametrizado, hechos agregados por separado y sin lectura del OLTP ni fallback demo. Se conectaron los cuatro endpoints y los datasets del explorador; paginación, orden y búsqueda se ejecutan en PostgreSQL con lista de columnas permitidas. El CSV conserva la protección contra fórmulas existente.

| Indicador | Fuente | Definición y filtros |
|---|---|---|
| Pedidos y clientes | hecho_pedido | Fecha de creación; modalidad, plan y geografía. Filtro de prenda por EXISTS sin duplicar pedidos. |
| Solicitadas, asignadas, canceladas | hecho_linea_pedido | Fecha del pedido; solicitudes incluyen canceladas y respaldo. Filtros de prenda; medidas pueden solaparse. |
| Cobros completados | hecho_pago | Fecha del pago, monto reconocido para estado completado; incluye pagos independientes si no hay filtro de pedido. No son ingresos netos. |
| Ticket | hecho_pago y hecho_pedido | Cobros completados vinculados a pedidos creados y pagados en el período, dividido entre esos pedidos distintos con cobros; excluye mensualidades sin pedido. |
| Inventario | hecho_inventario | Último snapshot; disponible / operativo, que excluye vendido y retirado. El período y filtros de pedido no modifican inventario. |
| Primer pedido observado y recurrentes | hecho_pedido | Primero observado en fuente; recurrente es dos o más pedidos en el período. |

Filtros de diseñador, estilo, talla y categoría afectan demanda, pedidos mediante semijoin e inventario; cobros y ticket se marcan N/A porque no existe asignación financiera por prenda. Centro y estado solo afectan inventario. El gráfico de categorías admite solapamientos: sus barras no deben sumarse como si fueran grupos exclusivos. Se muestran las tasas de asignación y cancelación calculadas sobre líneas solicitadas, además de las tallas de respaldo. La página de metodología explica que los datos son sintéticos.

## Seguridad y ejecución

Instancia dedicada de desarrollo: puerto 19547, escucha 127.0.0.1 y autenticación SCRAM; el directorio físico está fuera del repositorio. `.env` contiene únicamente la conexión privada de `rtr_app` y está ignorado por Git. Existe un archivo privado separado de credenciales administrativas y ETL en el directorio de trabajo; no compartirlo, publicarlo ni incluirlo en capturas o respaldos públicos. `rtr_app` solo tiene SELECT de DW y vistas; las pruebas verificaron rechazo de lectura OLTP y DELETE, y ausencia de INSERT, UPDATE, TRUNCATE, TEMP y CREATE en los ámbitos comprobados. `rtr_etl` ejecutó la carga con éxito. Deben revisarse periódicamente los permisos y proteger los archivos privados del equipo local.

Desde Git Bash, dentro de `04_app`:

```bash
powershell.exe -NoProfile -ExecutionPolicy Bypass -File ./data_pipeline/scripts/start_project.ps1
```

Abrir `http://127.0.0.1:18801`. Ctrl+C detiene FastAPI. Después, para detener solo el PostgreSQL del proyecto:

```bash
powershell.exe -NoProfile -ExecutionPolicy Bypass -File ./data_pipeline/scripts/stop_project.ps1
```

Los scripts dependen de PostgreSQL 17, la ruta local del clúster, el `.env` privado y la `.venv` existente. No vuelven a generar datos. Si cambia la ruta de OneDrive o se comparten los scripts con otro equipo, deben ajustarse. No se ha probado aún respaldo/restauración ni recuperación en otra computadora.

## Pruebas y evidencias

Se comprobó la API de los cuatro dashboards y se contrastó con SQL de conteos e importes; la prueba automatizada pasó usando la cuenta de solo lectura con el conjunto actual, incluyendo la conciliación de un filtro de categoría mediante EXISTS. Las 18 pruebas del modo demo también pasaron después de adaptar la prueba de conexión ausente a la nueva configuración. En Chrome sin interfaz visible se revisaron las cuatro pantallas y el explorador con la versión actual: aparecieron tarjetas y gráficos, 20 filas en la primera página, no se detectaron errores de JavaScript y en ancho móvil de 390 px no hubo desbordamiento horizontal. La solicitud automática de favicon inicialmente devolvió 404 en los registros del servidor; se corrigió con una respuesta 204. El filtro de categoría cambió la demanda de 16000 a 1385 y dejó cobros como N/A. En la versión anterior se probó modalidad Compra, filtro de diseñador y página 2 del explorador. Se probó el inicio del servidor tras detener PostgreSQL. Esto no equivale a revisar todas las combinaciones o dispositivos.

Con el conjunto actual y después de ANALYZE se midieron tres consultas mediante EXPLAIN ANALYZE: cobros mensuales de 2025 con índice de fecha, 14,334 ms; clientes recurrentes de 2025 con índice de fecha, 8,491 ms; demanda de 16000 líneas por diseñador con Hash Join y escaneo secuencial, 27,541 ms. Son mediciones puntuales sujetas a carga y caché, no porcentajes de mejora. Las consultas abarcan el volumen completo cuando corresponde, por lo que no se añadieron índices sin justificación adicional.

Saskia puede capturar en pgAdmin las 20 tablas OLTP, el modelo DW y una ejecución de conciliación; en VS Code, el generador, ETL y repositorio; y en la aplicación, cada panel, el filtro Compra, el N/A por diseñador y el explorador. Ocultar credenciales y señalar que los datos son sintéticos. El modelo original de Valentina se conserva; no atribuir la reconstrucción a Bruno. Pentaho fue localizado, pero no se ha ejecutado un job nuevo.
