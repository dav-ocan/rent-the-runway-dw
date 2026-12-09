# Definiciones de indicadores demo

**Alcance:** este documento conserva definiciones de demo. Para las definiciones vigentes del DW sintético y su evidencia SQL, consultar `../ENTREGA_FINAL.md` y `../data_pipeline/docs/CIERRE_FUNCIONAL.md`.

Todas las cifras provienen de datos sintéticos. Las fechas y modalidad filtran pedidos; plan, ciudad y estado geográfico filtran pedidos y pagos asociados. Los filtros de diseñador, estilo y talla seleccionan líneas y los pedidos que las contienen; ingresos y ticket quedan N/A porque el pago de un pedido no se puede atribuir a una prenda sin una regla validada. Centro y estado del inventario afectan solo inventario. Inventario también admite diseñador, estilo y talla, pero es una captura independiente de fechas, modalidad, plan y ubicación. Los pagos se seleccionan además por fecha de transacción; en la demo pagos y reembolsos coinciden con la fecha del pedido.

| Indicador | Fórmula y grano | Limitaciones |
|---|---|---|
| Ingresos netos | suma de pagos completados menos reembolsos completados, a grano de transacción | Solo pagos asociados a pedidos seleccionados; no representa margen. |
| Pedidos | cantidad de identificadores de pedido | Un pedido se cuenta una vez sin importar sus líneas. |
| Prendas solicitadas | líneas válidas | En demo cada línea representa una unidad. |
| Clientes con pedidos | clientes distintos en pedidos | Datos anónimos. |
| Clientes recurrentes | clientes con al menos dos pedidos en el período | No implica recurrencia histórica. |
| Primer pedido observado | clientes cuyo primer pedido registrado en la demo ocurrió en el período y que coinciden con los filtros | La historia disponible comienza en 2024; no garantiza que sean clientes nuevos en la realidad. |
| Ticket promedio | ingreso neto asociado / pedidos seleccionados | N/A si no hay pedidos. |
| Disponible | unidades con estado disponible en la captura | No suma snapshots ni responde a filtro temporal. |
| Disponibilidad | unidades disponibles / unidades de la captura filtrada × 100 | N/A si no hay unidades; su denominador cambia si se filtra el estado. |
| Variación | (actual − anterior) / anterior × 100 | N/A cuando el valor anterior es cero o cualquiera de los períodos está fuera de la cobertura. Se puede seleccionar el intervalo previo de igual duración o las mismas fechas del año anterior; el 29 de febrero se ajusta al 28 cuando corresponde. |

Los pagos se agregan por separado de las líneas para evitar duplicación. No se atribuyen ingresos a diseñadores o estilos. Las consultas SQL reales se documentarán una vez exista el DW definitivo.

Si el período consultado excede la cobertura declarada, los indicadores transaccionales aparecen N/A en lugar de cero; el inventario conserva su captura independiente. El repositorio futuro debe facilitar la cobertura real y distinguir información ausente de actividad nula.

La serie de clientes muestra, para cada intervalo seleccionado, clientes cuyo primer pedido observado en el conjunto completo cae en ese intervalo y clientes ya observados antes de ese intervalo. Son grupos mutuamente excluyentes dentro de cada intervalo; un mismo cliente puede aparecer en varios intervalos. Esta clasificación no es una predicción ni demuestra cuándo se incorporó realmente un cliente.
