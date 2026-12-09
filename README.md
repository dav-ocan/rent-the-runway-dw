# Rent the Runway — Analytics Edition

Proyecto académico de Bases de Datos II de la UEES: reconstrucción de un OLTP, extracción y carga hacia un Data Warehouse y aplicación de análisis. **Los datos del proyecto son sintéticos; no representan operaciones reales de Rent the Runway.**

## Arquitectura

`OLTP PostgreSQL → extracción y transformación SQL → staging → DW V2 → FastAPI → dashboards`

El DW implementa una constelación de hechos compartiendo dimensiones: pedidos, líneas de pedido, pagos e inventario. La aplicación ofrece modo `warehouse`, conectado al DW, y modo `demo`, con su propio conjunto ficticio. No usa la demo como sustituto cuando falla la conexión. Las consultas financieras presentan cobros completados; no se calculan ingresos netos sin una representación validada de reembolsos.

## Organización del repositorio

| Carpeta | Contenido y ubicación de la versión actual |
|---|---|
| [01_oltp](01_oltp/) | Referencia al [OLTP reconstruido y generador](04_app/data_pipeline/oltp/). |
| [02_data_warehouse](02_data_warehouse/) | Referencia al [DW V2](04_app/dw_extension/) y conservación de aportes originales del equipo. |
| [03_etl](03_etl/) | Referencia al [ETL SQL](04_app/data_pipeline/etl/) y sus [pruebas](04_app/data_pipeline/tests/). |
| [04_app](04_app/) | [FastAPI, interfaz y modo demo](04_app/README.md); contiene por ahora el pipeline y la ampliación aislada. |
| [05_documentation](05_documentation/) | Referencia al [índice de entrega](04_app/ENTREGA_FINAL.md) y [evidencias](04_app/docs/CAPTURAS_ENTREGA.md). |

Las implementaciones están temporalmente en `04_app` para preservar sus rutas y evitar copias divergentes. La integración en las carpetas del equipo debe acordarse y probarse antes de mover archivos. El DW original de Valentina se conserva; el OLTP incluido es una reconstrucción del diccionario del primer parcial, no el script original de Bruno.

## Capturas de la aplicación

![Executive Overview con datos sintéticos](04_app/docs/evidencias_auditoria/01_overview.png)

Otras capturas de Commercial, Customers, Inventory y Explorer se encuentran en la [guía de evidencias](04_app/docs/CAPTURAS_ENTREGA.md).

## Requisitos

- Python 3.12 y las dependencias de [requirements.txt](04_app/requirements.txt); `requirements-dev.txt` para pruebas.
- Para warehouse y ETL: PostgreSQL 17, `psql`, una base **nueva y autorizada** y una cuenta de aplicación con permisos de lectura sobre `dw_v2` y `analytics_v2`.
- Git Bash en Windows para los ejemplos siguientes. PostgreSQL y Python deben estar instalados o disponibles en PATH. El modo demo no necesita PostgreSQL.
- Sin servicios públicos, Neon o Render obligatorios. Las dependencias deben estar instaladas antes de una demostración sin Internet.

## Inicio rápido: modo demo

Desde la raíz del repositorio en Git Bash:

```bash
cd 04_app
py -3.12 -m venv .venv
./.venv/Scripts/python.exe -m pip install -r requirements.txt -r requirements-dev.txt
DATA_MODE=demo ./.venv/Scripts/python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8001
```

Abrir http://127.0.0.1:8001; detener con Ctrl+C. Si el puerto está ocupado, cambiarlo. El archivo `data/demo/dataset.json` es parte del modo demo y contiene información ficticia.

## Preparar el DW en una instalación nueva

El OLTP y el DW actuales se preparan en **una misma base PostgreSQL vacía y dedicada**, no en una base de otro integrante. Estos scripts crean esquemas y no se deben ejecutar sobre esquemas existentes. Configure de forma privada `PGHOST`, `PGPORT`, `PGUSER`, `PGDATABASE` y autenticación de `psql` para la base autorizada. Desde `04_app`:

```bash
psql -X -v ON_ERROR_STOP=1 -f data_pipeline/oltp/01_schema.sql
for f in dw_extension/sql/01_schema.sql dw_extension/sql/02_dimensions.sql dw_extension/sql/03_facts.sql dw_extension/sql/04_views.sql dw_extension/sql/05_indexes.sql dw_extension/sql/06_staging_etl.sql; do
  psql -X -v ON_ERROR_STOP=1 -f "$f" || break
done
```

Detenerse si algún comando falla. En la base nueva, para el perfil de presentación probado, elegir una fecha de corte que **no sea posterior al día de ejecución** y ejecutar:

```bash
psql -X -v ON_ERROR_STOP=1 -v clientes=1000 -v pedidos=8000 -v corte=2026-12-01 -f data_pipeline/oltp/02_generate.sql
psql -X -v ON_ERROR_STOP=1 -v corte=2026-12-01 -f data_pipeline/etl/01_cargar.sql
psql -X -v ON_ERROR_STOP=1 -f data_pipeline/tests/conciliacion_detallada.sql
```

La generación es para un OLTP vacío; no se debe repetir sobre uno poblado. El ETL utiliza y limpia staging propio y debe ejecutarse únicamente en un entorno autorizado. El corte de inventario refleja la captura sintética, no una serie histórica reconstruida. Consulte las instrucciones completas y limitaciones en [data_pipeline/README.md](04_app/data_pipeline/README.md).

Para conectar FastAPI, crear una cuenta de solo lectura en una instancia **dedicada y autorizada**, con un nombre nuevo. Por ejemplo, con los mismos parámetros de conexión configurados para la base de pruebas y una cuenta administradora autorizada:

```bash
createuser --pwprompt rtr_app
psql -X -v ON_ERROR_STOP=1 -c 'GRANT USAGE ON SCHEMA dw_v2, analytics_v2 TO rtr_app'
psql -X -v ON_ERROR_STOP=1 -c 'GRANT SELECT ON ALL TABLES IN SCHEMA dw_v2, analytics_v2 TO rtr_app'
```

Si el rol ya existe, no modificarlo sin comprobar su propósito y permisos. Revisar permisos heredados y acceso a los demás esquemas antes de usarlo. Después, crear en `04_app` un `.env` **privado** usando como guía [.env.example](04_app/.env.example), establecer `DATA_MODE=warehouse` y `DATABASE_URL` con una URL `postgresql+psycopg://...` para esa cuenta. No utilizar la cuenta administradora en FastAPI ni publicar contraseñas. Luego:

```bash
./.venv/Scripts/python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8001
```

La configuración privada y los datos de la base no se incluyen en Git; cada integrante debe crear sus propios roles y configuración. Los scripts `data_pipeline/scripts/start_project.ps1` y `stop_project.ps1` admiten `-DataDir` y `-PgCtl` o las variables `RTR_PGDATA` y `RTR_PG_CTL`; sin ellos utilizan rutas de la computadora de desarrollo. Por ejemplo, solo para un clúster propio y autorizado:

```powershell
.\data_pipeline\scripts\start_project.ps1 -DataDir 'C:\ruta\al\cluster_dedicado' -PgCtl 'C:\ruta\a\PostgreSQL\bin\pg_ctl.exe'
```

Los valores de ejemplo deben sustituirse, y los puertos 19547 y 18801 deben estar disponibles. No ejecutar un script de inicio o apagado que apunte a un clúster de otra persona. La ejecución en otra computadora no ha sido probada.

## Comprobación y entrega

```bash
DATA_MODE=demo ./.venv/Scripts/python.exe -m pytest -q tests
```

La prueba de integración `data_pipeline/tests/test_api_dw.py` necesita un DW de pruebas cargado, `DATA_MODE=warehouse`, `DATABASE_URL` privada y `RUN_WAREHOUSE_TESTS=1`; no está pensada para una base de terceros. El conjunto local conciliado, la restauración de prueba, capturas y la matriz de rúbrica se describen en [ENTREGA_FINAL.md](04_app/ENTREGA_FINAL.md). Los resultados son de ese entorno, no una garantía de instalaciones nuevas.

No incluir `.env`, contraseñas, directorios físicos de PostgreSQL, `.venv`, respaldos privados ni KTR con credenciales. Hay un ETL SQL funcional; no se ha validado un job Pentaho nuevo. El histórico del inventario y la semántica de reembolsos siguen limitados; además, el OLTP reconstruido y las reglas propuestas deben contrastarse con los aportes definitivos del equipo.
