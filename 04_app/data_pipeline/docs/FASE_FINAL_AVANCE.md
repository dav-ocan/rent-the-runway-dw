# Fase final: avance verificable

**Registro histórico:** la integración posterior, el nuevo conjunto y sus resultados se describen en [CIERRE_FUNCIONAL.md](CIERRE_FUNCIONAL.md).

En PostgreSQL 17, clúster exclusivo de pruebas local en el puerto 19547 y base `rtr_final_2026`, se generó un conjunto con 1000 clientes, 8000 pedidos, 16000 líneas, 8119 pagos, 144 unidades, 85 asignaciones, 85 devoluciones y 85 inspecciones. Se ejecutó el ETL dos veces con corte 2026-12-01. No se han generado snapshots históricos. Los estados, modalidades y pagos son sintéticos y las reglas son propuestas de la reconstrucción.

La conciliación detallada dio: 8000 pedidos, 16000 líneas, 1000 clientes con pedidos, 1000 recurrentes, 85 asignaciones, 1454 cancelaciones, 1600 tallas de respaldo, 100 unidades disponibles y 704285.00 de cobros completados, iguales en ambos esquemas. Comparaciones bidireccionales por mes, modalidad, diseñador y estilo, pago por estado/concepto e inventario por centro/estado dieron cero diferencias. No hay una conciliación de reembolsos netos porque el modelo fuente no los representa de manera inequívoca.

Se añadieron asignaciones únicas por unidad, devoluciones y limpiezas completas en fechas anteriores al corte, pagos independientes y cargos por retraso. Falta generar clientes sin pedido y de un solo pedido, suscripciones históricas, diversidad de pagos reembolsados con semántica comprobable, y estados reservada/en tránsito con operaciones coherentes. En esta ejecución siguen sin datos historial de pago y crédito de cuenta. El catálogo tiene seis diseñadores y 24 estilos; los volúmenes del requerimiento eran objetivos, no cifras logradas.

El adaptador de FastAPI ahora consulta exclusivamente metadatos y opciones de filtro desde DW V2; una prueba directa obtuvo el corte y las opciones. La conexión utiliza SQLAlchemy, timeout, transacción de solo lectura y sin fallback demo. Se probó con el usuario administrativo temporal, por tanto todavía hay que crear y probar una cuenta de lectura restringida. Indicadores y explorador en modo warehouse responden como no disponibles. No se han probado los dashboards en navegador con datos warehouse. No interpretar esta conexión parcial como integración completa.

Se localizaron Spoon.bat, Pan.bat y Kitchen.bat y el controlador `postgresql-42.2.23.jar`; no se ejecutó Pentaho y no hay KJB nuevo validado. La transformación SQL existente continúa siendo el pipeline funcional.

## Tres planes de consulta observados

Tras ANALYZE, con el conjunto indicado: cobros por mes de 2025 con índice de fecha, Bitmap Heap Scan y HashAggregate, 4,806 ms; clientes recurrentes 2025 con índice de fecha y HashAggregate, 2,871 ms; demanda por diseñador con escaneo secuencial y Hash Join sobre 16000 líneas, 22,014 ms. Tiempos de una sola ejecución, dependientes de caché y entorno; no demuestran mejora porcentual. El escaneo secuencial para agregar toda la tabla es razonable. No se añadieron índices nuevos sin evidencia.

## Pendientes antes de la presentación

- Implementar métricas, filtros, explorador y exportación de warehouse con consultas de grano correcto; contrastar endpoints, interfaz y SQL independiente.
- Corregir las etiquetas de ingresos netos: el ETL solo reconoce cobros completados, no ingresos netos.
- Crear cuenta de lectura y configurar autenticación segura para un entorno persistente. El clúster de pruebas usa `trust` local y NO debe exponerse ni usarse como servidor compartido.
- Añadir control de fallos y conciliación por fecha de corte, cobertura completa del snapshot, historial y auditoría de ejecución integral.
- Verificar navegación, gráficos y consola en navegador; prueba controlada de recuperación del pipeline; preparar respaldo y restauración; actualizar evidencias con resultados reales.
