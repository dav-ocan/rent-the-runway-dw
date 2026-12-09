import csv
import io
from datetime import date
from pathlib import Path
from typing import Literal

from fastapi import FastAPI, HTTPException, Query, Request
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse, StreamingResponse, Response
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from app.core.config import settings
from app.repositories.demo import DemoRepository, IncompatibleFilter
from app.repositories.warehouse import WarehouseRepository, WarehouseUnavailable
import plotly

ROOT = Path(__file__).resolve().parent
app = FastAPI(title=settings.app_name)
app.mount('/static', StaticFiles(directory=ROOT / 'static'), name='static')
templates = Jinja2Templates(directory=ROOT / 'templates')
repo = DemoRepository() if settings.data_mode == 'demo' else WarehouseRepository()
PAGES = {'overview': ('/', 'Executive Overview', 'THE BUSINESS REPORT.'), 'commercial': ('/commercial', 'Commercial Intelligence', 'THE COMMERCIAL EDITION.'), 'customers': ('/customers', 'Customer Intelligence', 'UNDERSTANDING THE CLIENT.'), 'inventory': ('/inventory', 'Inventory Intelligence', 'THE INVENTORY ARCHIVE.'), 'explorer': ('/explorer', 'Data Explorer', 'EXPLORE THE DATA.'), 'methodology': ('/methodology', 'Data Health & Methodology', 'BEHIND THE NUMBERS.')}
SETS = {'orders': ('orders', ['id', 'date', 'customer_id', 'modality', 'plan']), 'lines': ('lines', ['id', 'order_id', 'style_id', 'size', 'quantity', 'status', 'backup_size']), 'payments': ('payments', ['id', 'order_id', 'customer_id', 'date', 'amount_cents', 'kind', 'status']), 'customers': ('customers', ['id', 'city', 'state', 'plan']), 'inventory': ('inventory', ['id', 'style_id', 'size', 'center', 'status', 'snapshot'])}


@app.middleware('http')
async def security_headers(request, call_next):
    response = await call_next(request)
    response.headers['X-Content-Type-Options'] = 'nosniff'
    response.headers['X-Frame-Options'] = 'DENY'
    response.headers['Referrer-Policy'] = 'same-origin'
    return response


def data_source():
    try:
        return repo.source_info()
    except (WarehouseUnavailable, OSError, ValueError):
        raise HTTPException(status_code=503, detail='La fuente de datos configurada no está disponible.') from None


def filters(start, end, modality):
    if start > end:
        raise HTTPException(status_code=422, detail='La fecha inicial debe ser anterior o igual a la final.')
    if modality and modality not in ('Suscripción', 'Alquiler único', 'Compra'):
        raise HTTPException(status_code=422, detail='Modalidad no válida.')
    if start.year < 1900 or end.year > 2100:
        raise HTTPException(status_code=422, detail='El período debe estar entre los años 1900 y 2100.')
    return start.isoformat(), end.isoformat(), modality


def dimensions_for(request):
    options = repo.options()['dimensions']
    result = {}
    for key, choices in options.items():
        value = request.query_params.get(key, '')
        allowed = [entry['value'] if isinstance(entry, dict) else entry for entry in choices]
        if value and value not in allowed:
            raise HTTPException(status_code=422, detail=f'Valor no válido para el filtro {key}.')
        if value:
            result[key] = value
    return result


def meta(info, start=None, end=None, modality=None):
    return {'data_mode': info['mode'], 'data_as_of': info['as_of'], 'coverage_start': info.get('coverage_start'), 'inventory_as_of': info['inventory_snapshot'], 'synthetic': info['synthetic'], 'currency': 'USD', 'filters': {'start': start, 'end': end, 'modality': modality}}


@app.exception_handler(WarehouseUnavailable)
async def warehouse_unavailable(request, exc):
    return JSONResponse(status_code=503, content={'detail': 'La fuente de datos configurada no está disponible.'})


@app.exception_handler(IncompatibleFilter)
async def incompatible_filter(request, exc):
    return JSONResponse(status_code=422, content={'detail': str(exc)})


@app.get('/health')
def health():
    return {'status': 'ok'}


@app.get('/favicon.ico', include_in_schema=False)
def favicon():
    return Response(status_code=204)


@app.get('/assets/plotly.min.js', include_in_schema=False)
def plotly_asset():
    return FileResponse(Path(plotly.__file__).parent / 'package_data' / 'plotly.min.js', media_type='application/javascript')


@app.get('/ready')
def ready():
    data_source()
    return {'status': 'ready', 'data_mode': settings.data_mode}


@app.get('/', response_class=HTMLResponse)
@app.get('/commercial', response_class=HTMLResponse)
@app.get('/customers', response_class=HTMLResponse)
@app.get('/inventory', response_class=HTMLResponse)
@app.get('/explorer', response_class=HTMLResponse)
@app.get('/methodology', response_class=HTMLResponse)
def page(request: Request):
    key = 'overview' if request.url.path == '/' else request.url.path[1:]
    return templates.TemplateResponse(request=request, name='overview.html', context={'page': key, 'pages': PAGES, 'data_mode': settings.data_mode})


@app.get('/api/v1/filters')
def filter_options():
    info = data_source()
    return {'data': repo.options(), 'meta': meta(info)}


@app.get('/api/v1/data-status')
def data_status():
    info = data_source()
    return {'data': {'source': info['source'], 'etl_last_run': info['etl_last_run'], 'inventory_snapshot': info['inventory_snapshot']}, 'meta': meta(info)}


@app.get('/api/v1/metrics/definitions')
def definitions():
    if settings.data_mode == 'warehouse':
        return {'data': {'revenue': 'Cobros completados por fecha de pago; no son ingresos netos.', 'orders': 'Pedidos distintos por fecha de creación.', 'customers': 'Clientes distintos con pedidos.', 'garments': 'Todas las líneas solicitadas, incluidas canceladas y respaldos.', 'average_ticket': 'Cobros completados de pedidos creados y pagados en el período dividido entre esos pedidos con cobros.', 'available': 'Unidades disponibles en el último snapshot.'}}
    return {'data': {'revenue': 'Pagos completados menos reembolsos completados.', 'orders': 'Pedidos distintos.', 'customers': 'Clientes distintos con pedidos.', 'garments': 'Líneas válidas solicitadas.', 'average_ticket': 'Ingresos netos vinculados a pedidos dividido para pedidos.', 'available': 'Unidades disponibles en el snapshot.'}}


@app.get('/api/v1/overview')
@app.get('/api/v1/commercial')
@app.get('/api/v1/customers')
@app.get('/api/v1/inventory')
def analytics(request: Request, start: date = date(2024, 1, 1), end: date = date(2026, 11, 30), modality: str | None = None, comparison: Literal['previous', 'year'] = 'previous', time_grain: Literal['year', 'quarter', 'month', 'day'] = 'month'):
    start_s, end_s, modality = filters(start, end, modality)
    info = data_source()
    dims = dimensions_for(request)
    metadata = meta(info, start_s, end_s, modality)
    metadata['filters'].update(dims)
    metadata['filters'].update({'comparison': comparison, 'time_grain': time_grain})
    return {'data': repo.analytics(start_s, end_s, modality, dims, comparison, time_grain), 'meta': metadata}


@app.get('/api/v1/explorer')
def explorer(request: Request, dataset: Literal['orders', 'lines', 'payments', 'customers', 'inventory'] = 'orders', start: date = date(2024, 1, 1), end: date = date(2026, 11, 30), modality: str | None = None, search: str = Query('', max_length=100), page: int = Query(1, ge=1), page_size: int = Query(20, ge=1, le=100), sort: str = 'id', direction: Literal['asc', 'desc'] = 'asc', columns: str = ''):
    info = data_source()
    start_s, end_s, modality = filters(start, end, modality)
    allowed = SETS[dataset][1]
    selected = selected_columns(columns, allowed)
    if sort not in allowed:
        raise HTTPException(status_code=422, detail='Columna de ordenación no permitida.')
    dims = dimensions_for(request)
    rows, total = repo.explore(dataset, start_s, end_s, modality, dims, search, sort, direction, (page - 1) * page_size, page_size)
    metadata = meta(info, start_s, end_s, modality)
    metadata['filters'].update(dims)
    return {'data': {'columns': selected, 'available_columns': allowed, 'rows': [{k: row[k] for k in selected} for row in rows], 'total': total, 'page': page, 'page_size': page_size}, 'meta': metadata}


def selected_columns(requested, allowed):
    selected = requested.split(',') if requested else allowed
    if len(set(selected)) != len(selected) or not all(col in allowed for col in selected):
        raise HTTPException(status_code=422, detail='Columnas no permitidas.')
    return selected


@app.get('/api/v1/explorer/export')
def export(request: Request, dataset: Literal['orders', 'lines', 'payments', 'customers', 'inventory'] = 'orders', start: date = date(2024, 1, 1), end: date = date(2026, 11, 30), modality: str | None = None, search: str = Query('', max_length=100), columns: str = ''):
    data_source()
    start_s, end_s, modality = filters(start, end, modality)
    allowed = SETS[dataset][1]
    columns = selected_columns(columns, allowed)
    rows, total = repo.explore(dataset, start_s, end_s, modality, dimensions_for(request), search, 'id', 'asc', 0, 10000)
    output = io.StringIO(newline='')
    writer = csv.DictWriter(output, fieldnames=columns)
    writer.writeheader()
    for row in rows:
        writer.writerow({key: "'" + row[key] if isinstance(row[key], str) and (row[key].lstrip(' ').startswith(('\t', '\r', '\n')) or row[key].lstrip().startswith(('=', '+', '-', '@'))) else row[key] for key in columns})
    return StreamingResponse(iter(['\ufeff' + output.getvalue()]), media_type='text/csv; charset=utf-8', headers={'Content-Disposition': f'attachment; filename="{dataset}.csv"', 'X-Export-Total': str(total), 'X-Export-Truncated': str(total > len(rows)).lower()})
