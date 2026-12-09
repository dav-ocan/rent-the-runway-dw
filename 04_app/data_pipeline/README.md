# OLTP y ETL sintéticos de desarrollo

Se reconstruyeron 20 tablas a partir del diccionario del primer parcial; no se recuperó el DDL ejecutable original. El generador determinista crea operaciones ficticias y el ETL las carga a través de staging en `dw_extension`. FastAPI consulta el DW mediante una cuenta de lectura. Los datos son sintéticos y persisten limitaciones de cobertura empresarial y filtros. Consulta [CIERRE_FUNCIONAL.md](docs/CIERRE_FUNCIONAL.md) para los resultados, instrucciones de inicio y pendientes.

## Preparación

Necesita PostgreSQL y `psql`. Utilice una **base vacía y expresamente destinada a pruebas**. Estos scripts crean esquemas y fallan si ya existen; no elimine bases ni ejecute en el OLTP de un compañero. El OLTP y DW deben estar en la misma base. No se requiere red externa ni Pentaho para el proceso SQL. Configure previamente `PGHOST`, `PGPORT`, `PGUSER`, `PGDATABASE` y la autenticación privada de PostgreSQL; no suba contraseñas al repositorio.

Desde Git Bash, situado en `04_app`, por ejemplo con PostgreSQL 17 en la ubicación habitual de Windows:

```bash
export PATH="/c/Program Files/PostgreSQL/17/bin:$PATH"
export PGHOST=127.0.0.1
export PGPORT=5432
export PGUSER=USUARIO_DE_PRUEBAS
export PGDATABASE=BASE_DE_PRUEBAS_VACIA
```

Los valores anteriores deben corresponder a una base de pruebas ya creada; no asumen que el puerto 5432 sea seguro. En una base vacía, ejecute:

```bash
psql -X -v ON_ERROR_STOP=1 -f data_pipeline/oltp/01_schema.sql
for f in dw_extension/sql/01_schema.sql dw_extension/sql/02_dimensions.sql dw_extension/sql/03_facts.sql dw_extension/sql/04_views.sql dw_extension/sql/05_indexes.sql dw_extension/sql/06_staging_etl.sql; do
  psql -X -v ON_ERROR_STOP=1 -f "$f" || break
done
```

No continúe si cualquiera de los comandos falla. Solo sobre el esquema OLTP nuevo y vacío, genere el perfil pequeño y ejecute ETL y conciliación:

```bash
psql -X -v ON_ERROR_STOP=1 -v clientes=20 -v pedidos=60 -v corte=2026-12-01 -f data_pipeline/oltp/02_generate.sql
psql -X -v ON_ERROR_STOP=1 -v corte=2026-12-01 -f data_pipeline/etl/01_cargar.sql
psql -X -v ON_ERROR_STOP=1 -f data_pipeline/tests/conciliacion.sql
psql -X -v ON_ERROR_STOP=1 -f data_pipeline/tests/conciliacion_detallada.sql
```

El corte debe ser una fecha desde febrero de 2024 y no futura. Para un volumen mayor, sustituir los parámetros por `clientes=1000` y `pedidos=8000`. Se puede ejecutar nuevamente el ETL con el mismo corte; no ejecute de nuevo el generador sobre un OLTP poblado. El script de conciliación actual presupone que todos los pedidos y pagos generados están dentro del corte. No inicia FastAPI ni modifica sus variables.

## Archivos

- `oltp/01_schema.sql`: reconstrucción física y restricciones.
- `oltp/02_generate.sql`: datos sintéticos deterministas con parámetros de volumen y corte.
- `etl/01_cargar.sql`: extracción y transformación SQL, staging y publicación transaccional.
- `tests/conciliacion.sql`: controles disponibles para el conjunto generado completo.
- [Informe técnico y resultados de cierre](docs/CIERRE_FUNCIONAL.md).

La carpeta Pentaho localizada contiene `Spoon.bat`, pero no se ha ejecutado ni se ha creado un Job KJB; el proceso implementado es SQL. No incluya credenciales de la transformación original en los entregables.
