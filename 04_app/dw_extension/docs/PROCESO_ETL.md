# Proceso ETL y mapeo

Implementado: trece tablas staging y procedimiento `staging_v2.cargar_lote()`, que carga dimensiones y puente antes de hechos mediante claves naturales y UPSERT. La llamada es atómica en la transacción de PostgreSQL; no borra datos ausentes. Registra filas afectadas por tabla en `etl_ejecucion`. Un fallo revierte tanto carga como registros de auditoría, por lo que la captura persistente de fallos debe implementarse fuera de esa transacción. Las claves duplicadas en staging fallan y deben investigarse, no se eliminan arbitrariamente.

Pendiente: conexión y extracción desde OLTP, validaciones de origen, transformación, rechazos, normalización geográfica, captura real de inventario, calendarización, monitoreo externo y orquestación Pentaho. No hay KTR nuevo validado ni ETL integral OLTP → DW. Datos de la fixture entran directamente en staging y no representan los datos oficiales.

| Destino | Evidencia de origen | Trabajo pendiente |
|---|---|---|
| tiempo | Fechas de creación y uso observadas en transformación | Rango real y conversión explícita de zona horaria |
| prenda y categoría | talla, estilo, diseñador y categorías en KTR | Verificar relaciones y extraer todas las asociaciones |
| pedido y línea | pedido, linea_pedido y unidad_fisica en KTR | Validar DDL, identificadores, estados y reglas por modalidad |
| centro, plan, tipo y geografía | centro, suscripción/plan y dirección en KTR | Definir nulos, hash y normalización; contrastar con OLTP |
| cliente | Se requiere cliente por pedido | Verificar columna y anonimización estable con secreto fuera de Git |
| pago | Pago mencionado en requisitos | Confirmar tabla, claves, moneda, estados, fechas, reembolsos |
| inventario | unidad_fisica observada | Confirmar estados y capturar corte completo de la fecha real |

Las cargas de un mismo día actualizan o insertan unidades presentes. No eliminan unidades omitidas: una extracción incompleta puede dejar un snapshot incoherente. Para producción se requiere validar que el corte está completo y definir reemplazo transaccional antes de publicarlo. Snapshots previos no se borran. `sql/07_calendar.sql` es una plantilla parametrizada que requiere rango real; la zona de negocio todavía no está acordada.
