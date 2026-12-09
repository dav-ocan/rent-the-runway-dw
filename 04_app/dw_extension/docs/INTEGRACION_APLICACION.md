# Integración, filtros y evidencias

**Nota de versión:** este documento conserva el diagnóstico previo a la integración de warehouse. La implementación y las pruebas posteriores se describen en [ENTREGA_FINAL.md](../../ENTREGA_FINAL.md); las afirmaciones de integración pendiente a continuación son históricas.

La aplicación existente conserva su modo demo y diseño. `WarehouseRepository` aún no está conectado a V2: no afirmar que los dashboards usan estos datos. La implementación requiere recibir el OLTP, completar ETL y consensuar métricas; después adaptar el repositorio actual con consultas parametrizadas y comparar cada respuesta con SQL independiente. Acceso de la aplicación solo lectura; credenciales privadas y conexión separada de OLTP y DW.

| Métrica | Fecha | Filtros compatibles en principio | Estado |
|---|---|---|---|
| Pedidos | Creación | plan, modalidad, geografía, cliente | Vista mensual probada con fixture |
| Demanda | Creación | talla, diseñador, centro, categoría con EXISTS | Vista agregada probada con fixture; universo final pendiente |
| Pagos | Fecha de pago | cliente y modalidad si hay pedido asociado | Importes de prueba; cobros reconocidos no definidos |
| Inventario | Fecha snapshot | talla, diseñador, centro, estado | Último corte probado; estados y completitud pendientes |

No filtrar pagos por diseñador sin atribución financiera válida. Los totales por categorías superpuestas no se suman. Para ticket, agregar pagos por pedido antes de calcular y excluir pagos independientes, previa definición de cohortes y fechas. Cero, desconocido y no aplicable deben diferenciarse.

## Capturas auténticas para el informe

1. pgAdmin: mostrar los esquemas V2 en la base de pruebas y el ERD físico con las cuatro tablas de hechos y sus relaciones. Identificar entorno y fecha.
2. pgAdmin Query Tool: ejecutar `tests/verificar.sql` y mostrar su resultado; mostrar conteos de fixture e indicar expresamente que son sintéticos. No presentar como resultados oficiales.
3. Pentaho: capturar los siete flujos originales de Valentina y la configuración de salida donde se vea la opción de truncamiento, ocultando conexión, usuarios y contraseñas. El nuevo proceso aún no tiene transformación Pentaho validada.
4. VS Code: capturar scripts de hechos, staging y documentación; indicar que esta ampliación es trabajo propio y que el mapeo real está pendiente.
5. Aplicación: capturar dashboards y filtros existentes indicando la fuente activa demo; repetir con warehouse únicamente cuando esté integrado y conciliado.
6. GitHub: capturar rama y cambios solo después de que el equipo decida revisarlos y publicarlos. No fingir que se han subido.

Valentina aportó el modelo dimensional y transformación recibidos; Bruno debe confirmar sus aportes reales al compartir scripts y ETL. No atribuir a nadie trabajo no comprobado. Saskia puede usar esta documentación como base, diferenciando implementado, pendiente y datos de prueba.
