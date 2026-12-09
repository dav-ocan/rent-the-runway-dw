# Rent the Runway — Analytics Edition

Aplicación académica de Business Intelligence de la UEES, con seis secciones, API FastAPI y datos sintéticos. Puede usar la demo independiente o el DW V2 alimentado desde el OLTP reconstruido. Ninguno representa datos reales de Rent the Runway. La publicación en Internet no es un requisito. La guía de todo el proyecto se encuentra en el [README principal](../README.md).

## Iniciar en Git Bash

Desde esta carpeta (`04_app`):

```bash
./.venv/Scripts/python.exe -m pip install -r requirements.txt -r requirements-dev.txt
./.venv/Scripts/python.exe -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8001
```

Abre http://127.0.0.1:8001. Detén el servidor con Ctrl+C. Si el puerto está ocupado, cambia `8001`. Para crear el entorno por primera vez en PowerShell usa `py -3.12 -m venv .venv`. En Git Bash activa opcionalmente con `source .venv/Scripts/activate`.

## Datos, API y pruebas

El JSON demo ya está incluido y se puede regenerar con `./.venv/Scripts/python.exe scripts/generate_demo_data.py`. Semilla 20261202, corte 2026-11-30, 500 clientes, 100 estilos, 2.000 pedidos, 5.000 líneas, 2.500 pagos/reembolsos y 600 unidades. Las entidades y transacciones son sintéticas.

Consulta `/docs`, `/health` y `/ready`. Ejecuta `./.venv/Scripts/python.exe -m pytest -q`. El explorador permite búsqueda, selección de columnas, ordenamiento, paginación y exportación limitada a 10.000 filas. Los filtros incluyen diseñador, estilo, talla, plan, ciudad, centro y estado. Lee las reglas de compatibilidad en `docs/KPI_DEFINITIONS.md`: no se asignan ingresos a prendas y el inventario es una captura que no cambia al filtrar fecha, modalidad, plan o ciudad.

`DATA_MODE=warehouse` consulta PostgreSQL con la `DATABASE_URL` privada y no utiliza demo como alternativa silenciosa si la conexión falla. El DW sintético debe prepararse previamente y la cuenta de la aplicación debe tener solo lectura. Los scripts de inicio dedicados contienen rutas de la computadora de desarrollo y requieren adaptación en otras máquinas. No coloques credenciales en el repositorio. Consulta [entrega y limitaciones](ENTREGA_FINAL.md), [arquitectura](docs/ARCHITECTURE.md), [contrato de datos](docs/DATA_CONTRACT.md) y [métricas](docs/KPI_DEFINITIONS.md).
