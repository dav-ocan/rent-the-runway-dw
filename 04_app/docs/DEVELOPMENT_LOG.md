# Registro de desarrollo

Este registro conserva hitos históricos; el estado actual y la auditoría se describen en `../ENTREGA_FINAL.md`.

## Fases 0 y 1 — Fundación

Se inspeccionó el repositorio y se preparó la rama `david-app`. Se añadió una aplicación FastAPI con configuración por entorno, una página Jinja2, recursos CSS, comprobación `/health` y pruebas iniciales. Se conserva el alcance en `04_app`. La interfaz declara explícitamente que las métricas y el Data Warehouse aún no están disponibles.

La integración de datos, los indicadores, las demás secciones, Neon y el despliegue quedan pendientes. Consultar el reporte de ejecución para los resultados efectivos de instalación y pruebas.

Verificación: Python 3.12.10; pytest: 2 pruebas aprobadas y una advertencia de deprecación de Starlette/AnyIO. Las rutas /, /docs y /health respondieron correctamente en el servidor local. La descarga de Ruff quedó pendiente; no se realizó prueba visual en navegador. La actualización de referencias desde GitHub quedó pendiente por conexión; se usó la referencia origin/david-app disponible localmente.

## Desarrollo demo — 4 de diciembre de 2026

Se construyó un generador reproducible de datos sintéticos y sus repositorios, servicios de métricas, rutas API, secciones visuales, gráficos, filtros de período y modalidad y explorador con búsqueda, ordenamiento, paginación y CSV. Se prepararon los contratos y definiciones en `DATA_CONTRACT.md` y `KPI_DEFINITIONS.md`; no se ha integrado el DW. Se conservó el diseño editorial con una identidad propia inspirada en principios de moda e instituciones. La capa warehouse devuelve un error controlado hasta acordar el modelo dimensional, sin cambiar a datos ficticios.

La implementación demo es parcial respecto al prompt: faltan filtros de diseñador, estilo, talla y otras dimensiones; selección de columnas; drill-down por año/trimestre/día y drill-through completos; algunas visualizaciones de clientes; revisión móvil; el contrato físico, consultas SQL y optimización reales; integración y publicación. No se ha ejecutado ETL ni se han validado consultas contra Neon. Los gráficos temporales usan Plotly local; las clasificaciones usan barras HTML. La comparación actual es contra el período previo contiguo de igual duración, no una opción interanual configurable.

Se ejecutaron 5 pruebas con resultado satisfactorio y una advertencia de deprecación de Starlette/AnyIO. En una vista previa de escritorio se verificaron el overview con indicadores y gráfico y el explorador con sus 2.000 pedidos. No se ha realizado una revisión completa de interacciones ni móvil. Se instalaron SQLAlchemy, Psycopg, Plotly y Ruff en el entorno virtual; `pip check` no reportó conflictos.

## Ampliación de dashboards y filtros

Se agregaron filtros de diseñador, estilo, talla, plan, ciudad, centro y estado con validación y reglas de compatibilidad; el filtro de producto bloquea la atribución de ingresos. Se incorporó comparación con año anterior, agrupación temporal de año a día, selección de columnas y exportación consistente, acceso a datos desde tarjetas, métricas de clientes y nuevos gráficos. Se revisó en navegador el filtro de diseñador, el selector de columnas y la portada a ancho móvil. El cliente nuevo significa primer pedido observado en la demo, no alta real.

Verificación final: 9 pruebas aprobadas, con una advertencia de deprecación de Starlette/AnyIO; sintaxis de JavaScript comprobada. Continúan pendientes la integración y validación con el DW, la revisión completa de accesibilidad y todas las pantallas en móvil, y visualizaciones adicionales. No se ejecutaron consultas sobre Neon ni despliegue.

## Preparación para la integración

Se reemplazó la dependencia directa de la API del JSON completo por un contrato de repositorio para información de fuente, filtros, agregados y páginas acotadas. El adaptador demo implementa ese contrato; el adaptador DW sigue bloqueado hasta recibir el modelo físico y los permisos. Se agregaron filtro por estado geográfico, series de primera observación y clientes ya observados, resumen de pagos y reembolsos, acceso por teclado a datos de gráficos y guías para coordinar e ilustrar el trabajo. Se retiró la fecha de captura fija de las tarjetas: ahora proviene de metadatos de la fuente.

Se verificaron en navegador las series de clientes y la exploración de un mes; se revisaron las cabeceras de inventario y explorador a ancho móvil. La comprobación final en la copia de trabajo produjo 13 pruebas aprobadas y una advertencia de deprecación de Starlette/AnyIO; se verificó también la sintaxis de JavaScript. La validación de integración, permisos, índices, SQL y carga ETL sigue pendiente; la comprobación aislada de conectividad no certifica estas condiciones.

## Actualización de alcance — ejecución local

Se actualizó la arquitectura: FastAPI e interfaz funcionan localmente; el DW académico compartido se alojará en Neon. La publicación pública y Render dejan de ser requisitos. Se añadió el roadmap actual y una estrategia de copia autorizada del DW real a PostgreSQL local; no se ha realizado ni probado esa copia. Se amplió el comprobador de conexión para permitir un servidor local sin TLS cuando se configura explícitamente, manteniendo TLS obligatorio en conexiones remotas. No se instaló PostgreSQL, no se conectó a Neon y no se alteraron las carpetas del equipo.

Verificación del cambio de alcance: 15 pruebas aprobadas y una advertencia de deprecación Starlette/AnyIO. Git excluye la carpeta de respaldo y los archivos de entorno. No se ha probado una conexión o restauración real.

## Revisión de dashboards, interfaz y preparación de evidencias

Se revisaron los seis módulos en escritorio y un viewport móvil de 390 × 844, además del filtro de diseñador y su persistencia entre módulos. Se detectó que Restablecer fallaba por un conflicto de nombre en JavaScript; se corrigió y se comprobó en navegador. Se verificó el aviso de períodos fuera de cobertura, la navegación por Tab y la consola de la sesión corregida. La revisión no constituye una auditoría integral de accesibilidad ni de cada combinación posible.

Se añadió disponibilidad como porcentaje de unidades filtradas, precisión de centavos y protección para no presentar como cero un período sin cobertura. Se añadió un plan con casos conocidos para la futura comparación con SQL real y una guía específica para capturas y explicación de cada sección en el informe. La integración, consultas y validación del DW siguen pendientes del equipo.

Resultado de la verificación en la copia de trabajo: 18 pruebas aprobadas; una advertencia de deprecación de Starlette/AnyIO. La sintaxis JavaScript también se comprobó.
# Auditoría de entrega — 2026-12-08

Se creó respaldo lógico y copia de código sin `.env`; se restauró a `rtr_restauracion_auditoria` y se conciliaron métricas, 41 FK y cuatro endpoints. Se documentó y corrigió el fallo de recuperación ocasionado por un log abierto dentro del directorio de datos PostgreSQL; el arranque ahora usa log externo y se probó el reinicio. La evidencia y limitaciones están en `../ENTREGA_FINAL.md`.
