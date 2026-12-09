# Decisiones y pendientes

- Se usan claves naturales originales para simplificar la conciliación; no hay historial SCD 2. Atributos actuales no deben atribuirse como hechos históricos comprobados.
- Se propone un código de cliente estable y se excluyen datos personales de contacto; el método de seudonimización seguro requiere acordarse y no debe consistir en un hash fácil de revertir de un ID predecible.
- No se inventaron valores de enums, reglas financieras, zona horaria, filas desconocidas o no aplicables. NULL no distingue por sí mismo esos casos; resolver con reglas y miembros explícitos.
- Existen seis índices iniciales; su conveniencia debe comprobarse con volúmenes y EXPLAIN reales. No se generaron vistas materializadas.
- No se han probado Neon, permisos de servicio ni operaciones sobre bases existentes; no se han publicado cambios.
- Solicitar a Bruno DDL completo ejecutable, datos poblados autorizados, diccionario de 20 tablas, enums, ETL y reglas financieras. Solicitar a Valentina consultas de extracción originales y criterio de geografía, rangos de fechas, días y estados. Coordinar con todo el equipo la adopción de V2.
