# Revisión del modelo recibido de Valentina

## Material revisado

Se revisaron `scriptDatawarehouse.sql`, `Transformation.ktr` y los dos diagramas. Son artefactos de diseño y transformación; por sí solos no demuestran que el DW esté poblado, actualizado o disponible en Neon. El DDL propone siete tablas en `public`: `hecho_alquiler` y seis dimensiones. El archivo KTR referencia dos bases locales, no confirma una conexión Neon.

## Grano y medidas

El ETL agrupa líneas de pedido por fecha de creación del pedido, talla, centro, tipo de pedido, plan y geografía. `hecho_alquiler` guarda una fila por combinación y las medidas `unidades_solicitadas`, `unidades_asignadas`, `unidades_canceladas`, `unidades_talla_respaldo` y `dias_uso_total`. El grano es agregado: una fila no representa un pedido ni una persona. La fecha es de creación del pedido, no necesariamente de uso o pago.

Según el SQL del ETL, `unidades_solicitadas` es `count(*)` de líneas e incluye canceladas y tallas de respaldo. Las asignadas requieren unidad física y estado distinto de cancelada. Las canceladas cuentan el estado `cancelada` y las de respaldo cuentan el indicador correspondiente. Las categorías pueden solaparse; no sumarlas como si fueran grupos excluyentes. Acordar con el equipo la definición de demanda y cómo tratar cancelaciones y tallas de respaldo antes de usarla como KPI final.

## Qué permite la aplicación con este modelo

- Demanda agregada por fecha, trimestre, año, talla, estilo, diseñador, categoría, plan, tipo de pedido, centro y ubicación.
- Unidades solicitadas, asignadas, canceladas y de respaldo y días de uso, sujeto a validar calidad y significado con Bruno y Valentina.
- Ranking de diseñadores o estilos por unidades solicitadas y análisis temporal. El dato de centro puede ser «No asignado»; no equivale a inventario disponible.
- Un explorador de filas agregadas del hecho, etiquetado con su grano. No deben llamarse pedidos individuales.

## Qué no se puede calcular a partir de los archivos recibidos

- Ingresos netos, pagos, reembolsos y ticket promedio: no hay hecho de pagos ni importes cobrados. `precio_compra_referencia` y `precio_mensual` no son pagos reales.
- Número de pedidos únicos: el hecho no conserva identificador de pedido; contar filas o sumar líneas no equivale a contar pedidos.
- Clientes únicos, recurrentes o frecuentes: el modelo no conserva una dimensión o identificador de cliente en el hecho.
- Inventario disponible por estado y fecha: no existe hecho o snapshot de unidades físicas; las unidades asignadas a líneas no son inventario disponible.
- Última carga ETL y cobertura efectiva: `dim_tiempo` generada entre 2020 y 2035 es un calendario, no evidencia de actividad o de cargas completas. Se necesitan metadatos de carga y cobertura.

## Observaciones para coordinar con el equipo

1. Las siete salidas de Pentaho tienen `truncate=Y` y sus flujos son independientes. Antes de ejecutar la transformación, Bruno y Valentina deben comprobar el orden de carga, las claves foráneas, las opciones de truncado y qué ocurre ante un fallo o una segunda ejecución. La revisión del archivo no confirma que se haya ejecutado ni que sea segura repetirla.
2. `dim_centro` y `dim_plan` crean claves 0 para ausencia; confirmar que no existan claves 0 reales. Confirmar si hay direcciones o campos geográficos nulos, porque el `JOIN direccion` y la composición de `id_geografia` podrían excluir filas o producir claves nulas.
3. `dim_prenda` asigna una categoría mediante `min(c.nombre)` cuando existen varias; confirmar que una sola categoría sea suficiente o definir cómo representar la relación múltiple.
4. `dias_uso_total` depende de fechas completas de uso; acordar el tratamiento de fechas nulas, rangos inválidos y si el total incluye el último día.
5. El DDL usa `CREATE TABLE IF NOT EXISTS`, pero agrega restricciones `ALTER TABLE` por separado; revisar su comportamiento al repetir la creación. El script no debe ejecutarse desde la aplicación.
6. Los nombres `public`, tablas y columnas se basan en el archivo recibido. Verificar la estructura desplegada y la carga real antes de usarlos en producción.

## Datos y accesos necesarios para continuar

- Ubicación acordada del DW, base y esquema reales, diccionario, fecha de corte y confirmación de que ETL y tablas contienen datos válidos.
- Acceso de solo lectura a Neon o a una copia local autorizada, configurado mediante `.env` privado. No enviar contraseñas por el chat ni incluirlas en el repositorio.
- Resultados esperados de SQL independiente y reglas definitivas para validar cada medida y dimensión.
- Confirmar si el alcance se ajustará a análisis de alquiler agregado o si el equipo incorporará hechos o vistas de pagos, pedidos, clientes e inventario para sostener los indicadores completos.

## Preparación para la integración

Las consultas candidatas de `sql/candidatas_alquiler.sql` documentan un mapeo inicial de solo lectura para las medidas disponibles. Son plantillas parametrizadas, no fueron ejecutadas ni optimizadas y requieren validar esquema, datos y semántica. No activar `DATA_MODE=warehouse` hasta implementar el adaptador y verificar los resultados. No se debe rellenar con demo lo que falte en el DW.
