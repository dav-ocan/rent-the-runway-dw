# Plan de integración para GitHub

## Decisión de estructura

Mantener la implementación funcional en `04_app/data_pipeline` y `04_app/dw_extension` y utilizar referencias en `01_oltp`, `02_data_warehouse`, `03_etl` y `05_documentation`. El ETL y las instrucciones dependen de las rutas existentes; copiar o mover ahora produciría dos versiones o exigiría adaptar comandos y repetir pruebas. Las referencias no sustituyen ni modifican los modelos originales del equipo. La ubicación definitiva puede discutirse después con Bruno, Valentina y Saskia, mediante cambios revisados.

En `david-app` se observaron cambios anteriores sin commit y archivos nuevos de aplicación, pipeline, DW y documentación. En esa etapa aún no se habían creado commits ni realizado push o merge. Posteriormente se publicaron en `david-app` los commits `61e5380`, `3bc6472` y `898ecc7`. El 8 de diciembre de 2026, `git ls-remote --heads origin` mostró `main`, `david-app`, `bruno-etl`, `valentina-dw` y `saskia-docs` en `265dd442a86bf091d34b01862abed902a19f0c6c`; sus referencias locales coincidían con ese commit. Esto no detecta trabajo no publicado de otras personas ni cambios posteriores a la consulta. Antes de integrar, revisar las versiones que compartan y comparar los cambios reales. Los README y rutas compartidos pueden generar conflictos si se editan en paralelo; la reconstrucción OLTP no debe reemplazar automáticamente lo que entregue Bruno y `dw_extension` no reemplaza automáticamente el DW de Valentina.

## Qué publicar

El [manifiesto exacto](ARCHIVOS_PUBLICABLES.md) contiene los archivos candidatos al preparar esta propuesta. Incluye código y datos demo sintéticos necesarios para su ejecución; DDL, generador, ETL, pruebas, documentación y capturas auténticas. `INFORME_INDIVIDUAL_BASE.md` y `EXPOSICION_Y_EVIDENCIAS.md` se conservan localmente y se excluyen de Git. Los nombres de usuario locales y rutas de credenciales se han retirado de las ubicaciones señaladas; los scripts de inicio admiten rutas configurables y el funcionamiento en otra computadora aún no está probado.

Excluir `.env` y otros archivos de credenciales, `.venv`, cachés, logs, directorios físicos de PostgreSQL y backups locales. No agregar automáticamente los KTR originales recibidos: deben revisarse primero por posibles datos de conexión y coordinar su autoría. El dump sintético y los respaldos están fuera del repositorio y no forman parte de esta propuesta. Se compararon los archivos candidatos con las credenciales actuales sin imprimirlas y no hubo coincidencias exactas; esto no sustituye una revisión de seguridad completa.

## Commits propuestos — no ejecutados

Ejecutar solo cuando se haya decidido registrar y publicar estos cambios. Primero revisar `git status --short` y `git diff`; no mezclar en los commits archivos ajenos o cambios posteriores no revisados. Ejecutar desde la raíz del repositorio y revisar `git diff --cached` antes de cada commit.

### 1. OLTP, DW y ETL

```bash
git add 04_app/data_pipeline/oltp 04_app/data_pipeline/etl
git add 04_app/data_pipeline/tests/conciliacion.sql 04_app/data_pipeline/tests/conciliacion_detallada.sql
git add 04_app/dw_extension/sql 04_app/dw_extension/tests
git diff --cached --stat
git diff --cached
git commit -m "Implement synthetic OLTP and dimensional ETL"
```

### 2. Aplicación, configuración de ejemplo y pruebas

```bash
git add 04_app/app 04_app/data/demo/dataset.json 04_app/scripts 04_app/sql 04_app/tests
git add 04_app/.gitignore 04_app/.env.example 04_app/requirements.txt 04_app/requirements-dev.txt
git add 04_app/data_pipeline/tests/test_api_dw.py
git diff --cached --stat
git diff --cached
git commit -m "Integrate analytics app with warehouse"
```

### 3. Referencias, documentación y evidencias

```bash
git add README.md 01_oltp/INTEGRACION_TEMPORAL.md 02_data_warehouse/INTEGRACION_TEMPORAL.md
git add 03_etl/INTEGRACION_TEMPORAL.md 05_documentation/INTEGRACION_TEMPORAL.md
git add 04_app/README.md 04_app/ENTREGA_FINAL.md 04_app/docs
git add 04_app/dw_extension/README.md 04_app/dw_extension/docs
git add 04_app/data_pipeline/README.md 04_app/data_pipeline/docs 04_app/data_pipeline/scripts
git add 04_app/data_pipeline/tests/auditoria_consultas.sql 04_app/data_pipeline/tests/auditoria_optimizacion.sql
git diff --cached --stat
git diff --cached
git commit -m "Document project integration and validation"
```

El tercer comando agrupa `04_app/docs`; los dos borradores individuales están excluidos mediante `.gitignore` y se mantienen localmente. Antes del push comprobar `git status --short`, `git log --oneline -3` y la lista de archivos de cada commit. No añadir `.env` ni los informes ignorados, y no subir respaldos ni datos de conexión.

## Prueba antes y después

Se comprobó el modo demo y el endpoint warehouse antes de cambiar las referencias. Después de los cambios documentales y de sustituir el nombre fijo de usuario por `$env:USERPROFILE` en dos scripts locales, la ruta calculada del clúster existía, la API warehouse devolvió 8.000 pedidos y 16.000 líneas, pasaron 18 pruebas demo y una prueba de integración warehouse. No se han movido archivos funcionales ni se ha reiniciado el servidor con la nueva expresión de ruta; la ruta resuelta sí fue verificada. Las pruebas de restauración y navegador anteriores se describen en [ENTREGA_FINAL.md](../ENTREGA_FINAL.md).

Si más adelante se cambia físicamente la estructura, actualizar todos los `psql -f`, las referencias a `dw_extension`, los scripts de inicio, README, pruebas y enlaces; ejecutar generación y ETL en una base nueva, conciliaciones y tests de aplicación antes de retirar la ubicación anterior. No hacer esa migración hasta revisarla con el equipo.
