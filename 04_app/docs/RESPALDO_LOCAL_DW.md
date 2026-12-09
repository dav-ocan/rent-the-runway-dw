# Estrategia de respaldo local del Data Warehouse

**Plan pendiente de ejecutar**: todavía no tenemos el DW definitivo ni un respaldo real. La demo no es un respaldo del proyecto. No instalar PostgreSQL ni modificar instancias existentes sin autorización; acordar previamente con el equipo qué datos se pueden copiar y dónde se almacenarán.

## 1. Preparación con el equipo

- Confirmar la base, los esquemas analíticos y las dependencias autorizadas (vistas, funciones, tipos y extensiones); no asumir que `dw` o `analytics` existen. Una copia limitada por esquema puede omitir dependencias externas. No incluir OLTP o información sensible sin autorización expresa.
- Confirmar versión de PostgreSQL en Neon, herramientas `pg_dump` y `pg_restore`, permisos para leer el DW y capacidad del destino. La versión mayor de `pg_dump` no puede ser anterior a la del servidor de origen; validar compatibilidad con el destino y extensiones. Una cuenta capaz de respaldar puede requerir permisos distintos a la cuenta de solo lectura de la aplicación.
- Acordar un servidor PostgreSQL local y una **base nueva y vacía dedicada**, sin usar ni sobrescribir bases existentes. Verificar recuperación en un entorno autorizado y contar con un usuario local de aplicación de solo lectura. Si PostgreSQL no está disponible, acordar su instalación antes de hacerlo.
- Proteger el archivo: puede contener datos del proyecto. Mantenerlo fuera de Git y compartirlo solo con autorización. `.dump`, `.backup` y `backups/` están excluidos en `04_app/.gitignore`.

## 2. Crear el respaldo cuando el DW esté listo

Ejemplo para **Git Bash**, solamente después de sustituir los nombres de ejemplo por los confirmados con el equipo. Se solicita la contraseña de forma interactiva; no incluirla en el comando, capturas ni Git. Este ejemplo copia únicamente el esquema `dw` si existe y está autorizado; añadir los esquemas y dependencias acordados. La opción `-n` no incluye automáticamente dependencias de otros esquemas.

```bash
mkdir -p backups
PGSSLMODE=require pg_dump --host NEON_HOST --port 5432 --username NEON_USER --dbname NEON_DATABASE --schema dw --format custom --file backups/rtr_dw.dump --no-owner --no-privileges --password
```

Revisar que el comando termine correctamente y que el contenido corresponda al DW autorizado. El archivo es una instantánea de ese momento; conservar su fecha y cotejarla con la carga ETL. Según la [documentación de pg_dump](https://www.postgresql.org/docs/current/app-pgdump.html), hay que verificar compatibilidad de versiones y dependencias al restringir esquemas.

## 3. Restaurar solo en el destino autorizado

Después de confirmar la instancia local y la base vacía `rtr_dw_backup`, restaurar con una cuenta que tenga los permisos necesarios. Este ejemplo **no** crea ni elimina la base y no usa `--clean`:

```bash
pg_restore --host 127.0.0.1 --port 5432 --username LOCAL_RESTORE_USER --dbname rtr_dw_backup --no-owner --no-privileges --single-transaction --exit-on-error --password backups/rtr_dw.dump
```

Si falla, investigar el error y las dependencias antes de reintentar; la transacción única evita una restauración parcialmente aplicada cuando es compatible con el archivo. Con `--no-owner` y `--no-privileges` no se reconstruyen propietarios ni permisos originales: configurar por separado una cuenta local con acceso de solo lectura. Ver [pg_restore](https://www.postgresql.org/docs/current/app-pgrestore.html).

## 4. Cambiar la fuente y validar

Una vez implementado y probado `WarehouseRepository`, cambiar en el `.env` privado de la aplicación `DATA_MODE=warehouse` y `DATABASE_URL` por la conexión del lector local. Usar una URL PostgreSQL equivalente a la de Neon, cambiando únicamente host, puerto, base y credenciales. `sslmode=disable` solo es admisible para un PostgreSQL en la propia máquina cuando el equipo lo haya decidido; para Neon se exige TLS. No guardar credenciales reales en el ejemplo, el repositorio o capturas.

Comprobar `/ready` y comparar el mismo período, filtros, conteos y KPIs contra Neon y consultas SQL independientes. Probar la presentación con Internet desconectado únicamente después de verificar que la copia local contiene el mismo DW y que los recursos gráficos y fuentes están disponibles. Registrar fecha del respaldo, versiones, resultados y limitaciones reales.

**Estado actual:** no se ha creado ni restaurado un respaldo, no se ha instalado PostgreSQL local y el modo warehouse aún devuelve 503. La prueba `python -m scripts.validate_connection` solo comprueba conectividad; no valida permisos ni integra el DW.
