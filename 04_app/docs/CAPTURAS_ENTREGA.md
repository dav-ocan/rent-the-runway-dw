# Guía ordenada de capturas para el informe

Las capturas de navegador se generaron desde la aplicación real con datos sintéticos. Revisar fecha, período y leyendas antes de utilizarlas. No mostrar `.env`, contraseñas, tokens ni cadenas de conexión.

| Archivo sugerido | Qué abrir y qué debe verse | Demuestra | Apartado |
|---|---|---|---|
| `01_overview.png` | [Captura existente](evidencias_auditoria/01_overview.png): página inicial, fuente warehouse y KPIs | Aplicación y valores del período | Contribución y resultados |
| `02_commercial.png` | [Captura existente](evidencias_auditoria/02_commercial.png): tendencias, tasas y categorías | Visualización comercial | Aplicación e indicadores |
| `03_customers.png` | [Captura existente](evidencias_auditoria/03_customers.png): recurrentes y ranking seudónimo | Análisis de clientes | Resultados |
| `04_inventory.png` | [Captura existente](evidencias_auditoria/04_inventory.png): estado y fecha de captura | Inventario de un snapshot | Modelo e indicadores |
| `05_explorer.png` | [Captura existente](evidencias_auditoria/05_explorer.png): tabla y paginación | Exploración | Aplicación |
| `06_methodology.png` | [Captura existente](evidencias_auditoria/06_methodology.png): fuente y definiciones | Procedencia sintética y metodología | Calidad y limitaciones |
| `07_categoria.png` | [Captura existente](evidencias_auditoria/07_categoria.png): categoría activa, demanda y N/A | Filtro sin atribuir cobros a prendas | Decisiones técnicas |
| `08_pgadmin_modelo.png` | pgAdmin, base `rtr_cierre_v2`, esquemas `oltp` y `dw_v2` o ERD generado desde tablas físicas; ocultar datos de conexión | Tablas y relaciones implementadas | OLTP y diseño dimensional |
| `09_pgadmin_conciliacion.png` | Query Tool: ejecutar `data_pipeline/tests/auditoria_consultas.sql` y mostrar resultado OLTP/DW | Conteos, cobros y ticket conciliados | ETL y resultados |
| `10_vscode_etl.png` | VS Code: `data_pipeline/etl/01_cargar.sql`, zona de extracción, staging y `CALL`; ocultar terminal con credenciales | Código del proceso | ETL |
| `11_vscode_warehouse.png` | VS Code: `app/repositories/warehouse.py`, consultas por hecho y filtro `EXISTS` | Cálculos y prevención de duplicación | Decisiones técnicas |
| `12_planes_sql.png` | VS Code o pgAdmin: [planes guardados](evidencias_auditoria/planes_sql.txt) y SQL de optimización | Planes y tiempos medidos | Optimización |
| `13_github_revision.png` | GitHub, rama o cambios **cuando el equipo decida publicarlos**; captura actual no existe | Versionado real | Anexos; no atribuir un commit inexistente |

Pentaho: no hay un job nuevo ejecutado. Solo capturar el flujo original de Valentina o un job nuevo si se ejecuta y verifica; indicar autoría y ocultar credenciales. No usar una captura de Kitchen sin job como evidencia de ETL completado.
