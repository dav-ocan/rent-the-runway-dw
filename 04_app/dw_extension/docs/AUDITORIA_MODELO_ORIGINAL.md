# Auditoría del modelo y transformación recibidos

El SQL de Valentina define seis dimensiones y `public.hecho_alquiler`; la transformación Pentaho contiene siete flujos independientes Table Input → Table Output. Las salidas indican truncamiento y commits de 1000 filas. Se examinó también el diagrama de pgAdmin, pero una captura no prueba datos cargados ni conectividad actual. Las referencias locales de ramas de Bruno y Valentina no aportaron un DDL OLTP ejecutable. El PDF de primer parcial localizado contiene instrucciones, no el diccionario de las 20 tablas.

| Hallazgo | Consecuencia | Tratamiento en V2 |
|---|---|---|
| Flujos paralelos sin dependencia | Hechos pueden llegar antes de dimensiones | Carga ordenada desde staging; extracción Pentaho pendiente |
| Truncamiento de dimensiones | Falla con claves foráneas o elimina datos | UPSERT sin TRUNCATE |
| Commits parciales | Inconsistencia al fallar | Una llamada transaccional; fallo revierte carga y auditoría |
| Solo hecho agregado | No identifica pedidos ni clientes | Hechos separados de pedido y línea |
| Sin pagos | No demuestra ingresos | Hecho pago con monto reconocido desconocido hasta validar fuente |
| Sin inventario histórico | No permite disponibilidad por fecha | Snapshot por unidad y día; generación real pendiente |
| Incluye modalidades de pedido | Llamarlo exclusivamente alquiler induce error | Vista conserva modalidades; filtrar solo cuando se conozcan valores |
| Precio de referencia | No equivale a cobro | Separado de hecho pago |
| Categoría mediante MIN | Descarta asociaciones | Puente estilo-categoría y semijoin |
| Fechas de uso previstas | No prueban uso efectivo | Métrica denominada días previstos; regla por confirmar |
| Métricas de líneas se solapan | Sus sumas no son particiones | Indicadores independientes |
| Calendario fijo 2020–2035 | Puede faltar cobertura | Plantilla parametrizada; rango y zona horaria pendientes |
| Hash geográfico | Variantes producen identidades distintas | Normalización y transición de claves pendientes de acordar |

El procedimiento V2 no corrige ni reemplaza el KTR original. Su comportamiento frente a datos de fuente solo puede evaluarse al disponer del OLTP ejecutable.
