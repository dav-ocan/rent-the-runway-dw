# Modelo dimensional V2

Implementación física en una instancia temporal PostgreSQL 17: nueve tablas de dimensiones/puente, cuatro hechos y una tabla de auditoría en `dw_v2`; trece tablas de staging y tres vistas analíticas. Una constelación comparte dimensiones entre hechos de distintos procesos, a diferencia de una estrella con un único hecho central. La implementación es una base de desarrollo, sujeta al OLTP real.

| Hecho | Grano | Clave | Uso |
|---|---|---|---|
| hecho_pedido | Un pedido | id_pedido | Conteo de pedidos y clientes |
| hecho_linea_pedido | Una línea | id_linea | Demanda, cancelaciones y respaldo |
| hecho_pago | Una transacción | id_pago | Montos de transacciones; reconocimiento aún sin definir |
| hecho_inventario | Una unidad por fecha | fecha_snapshot, id_unidad_fisica | Inventario en un corte |

Tiempo utiliza fecha diaria, ISO semana y año ISO. Prenda conserva talla → estilo → diseñador. Geografía conserva estado → ciudad → código postal. `puente_estilo_categoria` conserva asociaciones múltiples y no tiene FK a estilo porque no existe una tabla dimensión de estilo separada; su integridad respecto de los estilos debe validarse en ETL. Cliente usa ID de origen y código analítico sin datos de contacto. Claves naturales y SCD 1 actualizan atributos, por lo que no prueban valores históricos. FKs opcionales usan NULL; la distinción formal entre desconocido y no aplicable requiere reglas y miembros acordados con el equipo.

```mermaid
erDiagram
 DIM_TIEMPO ||--o{ HECHO_PEDIDO : fecha
 DIM_CLIENTE o|--o{ HECHO_PEDIDO : cliente
 DIM_PLAN o|--o{ HECHO_PEDIDO : plan
 DIM_GEOGRAFIA o|--o{ HECHO_PEDIDO : destino
 DIM_TIPO_PEDIDO o|--o{ HECHO_PEDIDO : modalidad
 HECHO_PEDIDO ||--o{ HECHO_LINEA_PEDIDO : contiene
 DIM_TIEMPO ||--o{ HECHO_LINEA_PEDIDO : fecha
 DIM_PRENDA ||--o{ HECHO_LINEA_PEDIDO : talla
 DIM_CENTRO o|--o{ HECHO_LINEA_PEDIDO : centro
 HECHO_PEDIDO o|--o{ HECHO_PAGO : asociado
 DIM_CLIENTE o|--o{ HECHO_PAGO : cliente
 DIM_TIEMPO ||--o{ HECHO_PAGO : fecha
 DIM_PRENDA ||--o{ HECHO_INVENTARIO : talla
 DIM_CENTRO o|--o{ HECHO_INVENTARIO : centro
 DIM_TIEMPO ||--o{ HECHO_INVENTARIO : corte
 DIM_CATEGORIA ||--o{ PUENTE_ESTILO_CATEGORIA : categoria
```

El puente utiliza `id_estilo` de prenda como relación lógica, no FK física; no se representa como relación física en el diagrama. La vista `analytics_v2.hecho_alquiler` incluye modalidades y usa `dias_uso_previstos`, no días reales. Las medidas asignada y cancelada son NULL si no se conocen; `SUM` ignora NULL, por lo que consumidores deben verificar completitud antes de mostrar totales.
