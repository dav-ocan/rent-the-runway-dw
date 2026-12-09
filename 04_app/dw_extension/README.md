# Ampliación aislada del DW Rent the Runway

Esta carpeta contiene la ampliación de desarrollo del DW. La prueba original de esta carpeta carga una fixture directamente en staging; posteriormente se implementó y probó un [pipeline OLTP → ETL → DW](../data_pipeline/) y la aplicación quedó conectada al DW sintético. No sustituye el modelo original de Valentina ni se presenta como versión oficial acordada con todo el equipo. Consulta el [estado actual y limitaciones](../ENTREGA_FINAL.md).

## Ejecución local

Usar únicamente una base PostgreSQL de pruebas vacía, creada y autorizada por el equipo. No ejecutar en una base existente que tenga los esquemas `dw_v2`, `staging_v2` o `analytics_v2`: los scripts crean objetos sin eliminarlos. Configurar la conexión de psql mediante `PGHOST`, `PGPORT`, `PGUSER`, `PGDATABASE` y, si se necesita, un mecanismo privado como `PGPASSFILE`. Nunca subir credenciales.

Desde esta carpeta, en Git Bash, ejecutar cada línea en el orden indicado:

```bash
set -e
for archivo in sql/01_schema.sql sql/02_dimensions.sql sql/03_facts.sql sql/04_views.sql sql/05_indexes.sql sql/06_staging_etl.sql; do
  psql -X -v ON_ERROR_STOP=1 -f "$archivo"
done
psql -X -v ON_ERROR_STOP=1 -f tests/fixture.sql
psql -X -v ON_ERROR_STOP=1 -c 'CALL staging_v2.cargar_lote(); CALL staging_v2.cargar_lote();'
psql -X -v ON_ERROR_STOP=1 -f tests/verificar.sql
psql -X -v ON_ERROR_STOP=1 -f tests/fallo_atomico.sql
```

Ejecutar los pasos siguientes solo si los anteriores terminaron sin error. La fixture es sintética, modifica staging y es para una base de pruebas. El calendario parametrizado `sql/07_calendar.sql` es una plantilla para SQLAlchemy y no se ejecuta tal cual con psql. No ejecuta una extracción de producción. Para la carga real falta construir los extractores una vez se reciba el DDL y los datos del OLTP.

Documentación: [modelo](docs/MODELO_DIMENSIONAL_V2.md), [auditoría](docs/AUDITORIA_MODELO_ORIGINAL.md), [ETL y mapeo](docs/PROCESO_ETL.md), [validación](docs/VALIDACION_RESULTADOS.md), [aplicación y evidencias](docs/INTEGRACION_APLICACION.md).
