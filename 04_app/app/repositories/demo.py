import json
from functools import lru_cache
from pathlib import Path
from app.services.analytics import compare, select_data

DATA = Path(__file__).resolve().parents[2] / 'data' / 'demo' / 'dataset.json'


class IncompatibleFilter(Exception):
    pass


class DemoRepository:
    @lru_cache(maxsize=1)
    def load(self):
        return json.loads(DATA.read_text(encoding='utf-8'))

    def source_info(self):
        data = self.load()
        return {'mode': 'demo', 'as_of': data['meta']['as_of'], 'coverage_start': data['meta'].get('coverage_start', '2024-01-01'), 'synthetic': True, 'source': 'Datos sintéticos generados para demostración', 'etl_last_run': None, 'inventory_snapshot': data['meta']['as_of']}

    def options(self):
        data = self.load()
        dimensions = {'designer': data['designers'], 'style': [{'value': str(s['id']), 'label': s['name']} for s in data['styles']], 'size': sorted({u['size'] for u in data['inventory']}), 'plan': data['plans'], 'city': sorted({c['city'] for c in data['customers']}), 'state': sorted({c['state'] for c in data['customers']}), 'center': sorted({u['center'] for u in data['inventory']}), 'inventory_status': sorted({u['status'] for u in data['inventory']})}
        return {'modalities': ['Suscripción', 'Alquiler único', 'Compra'], 'start': '2024-01-01', 'end': data['meta']['as_of'], 'dimensions': dimensions}

    def analytics(self, start, end, modality, dimensions, comparison, time_grain):
        return compare(self.load(), start, end, modality, dimensions, comparison, time_grain)

    def explore(self, dataset, start, end, modality, dimensions, search, sort, direction, offset, limit):
        data = self.load()
        orders, lines, payments, inventory, product_filter = select_data(data, start, end, modality, dimensions)
        if dataset == 'payments' and product_filter:
            raise IncompatibleFilter('No se pueden atribuir pagos a prendas. Quite los filtros de diseñador, estilo y talla.')
        if dataset == 'customers':
            ids = {o['customer_id'] for o in orders}
            items = [r for r in data['customers'] if r['id'] in ids]
        else:
            items = {'orders': orders, 'lines': lines, 'payments': payments, 'inventory': inventory}[dataset]
        if search:
            items = [row for row in items if search.casefold() in ' '.join(str(v) for v in row.values()).casefold()]
        items = sorted(items, key=lambda row: (row[sort] is None, row[sort] if isinstance(row[sort], (int, float)) else str(row[sort]).casefold()), reverse=direction == 'desc')
        return items[offset:offset + limit], len(items)
