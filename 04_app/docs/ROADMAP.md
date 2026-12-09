# Roadmap — ejecución local y DW compartido

Objetivo final: aplicación FastAPI en localhost que consulte el DW académico en PostgreSQL/Neon, con respaldo autorizado del mismo DW en PostgreSQL local. La publicación en Internet no forma parte de la entrega.

| Fase | Estado actual | Próximo trabajo |
|---|---|---|
| 0. Auditoría y entorno | Realizada | Mantener `david-app` y verificar Git antes de cada cambio. |
| 1. Fundación FastAPI | Funcional | Mantener ejecución local y pruebas. |
| 2. Identidad y navegación | En progreso | Revisar integralmente responsive y accesibilidad sin cambiar la dirección editorial. |
| 3. Datos demo | Funcional con límites | Ajustar definiciones al acuerdo del equipo; los datos son ficticios y reproducibles. |
| 4. Executive Overview | Funcional en demo; en progreso | Revisar indicadores y gráficos con los criterios definitivos. |
| 5. Commercial, Customers, Inventory | Funcionales en demo; en progreso | Completar revisiones de visualizaciones, filtros y estados, priorizando los cuatro dashboards. |
| 6. Explorer y metodología | Parcialmente funcionales | Ampliar detalle, documentación y pruebas donde haga falta. |
| 7. DW y Neon | Pendiente del equipo | Obtener esquema y datos, mapear grano/columnas, implementar SQL parametrizado, validar cifras y permisos. |
| 8. Calidad y presentación local | En progreso | Pruebas reales en escritorio y móvil, evidencia, guía de exposición y respaldo/restauración real cuando exista el DW. |

No hay conexión real al DW: `WarehouseRepository` devuelve 503. Cambiar una URL no es suficiente hasta implementar y validar ese adaptador. Render y publicación no son requerimientos. El registro histórico conserva las decisiones de etapas anteriores.
