from collections import Counter, defaultdict
from datetime import date, timedelta

PRODUCT_FILTERS = ('designer', 'style', 'size')
INVENTORY_FILTERS = ('designer', 'style', 'size', 'center', 'inventory_status')
SNAPSHOT_METRICS = ('available', 'availability_rate', 'inventory_total', 'reserved', 'transit', 'cleaning', 'sold', 'retired')


def net_cents(payments):
    return sum(p['amount_cents'] * (-1 if p['kind'] == 'reembolso' else 1) for p in payments if p['status'] == 'completado')


def select_data(data, start, end, modality=None, dimensions=None):
    d = dimensions or {}
    styles = {s['id']: s for s in data['styles']}
    customers = {c['id']: c for c in data['customers']}
    orders = [o for o in data['orders'] if start <= o['date'] <= end and (not modality or o['modality'] == modality) and (not d.get('plan') or o['plan'] == d['plan']) and (not d.get('city') or customers[o['customer_id']]['city'] == d['city']) and (not d.get('state') or customers[o['customer_id']].get('state') == d['state'])]
    order_ids = {o['id'] for o in orders}
    def matches_product(item):
        style = styles[item['style_id']]
        return (not d.get('designer') or style['designer'] == d['designer']) and (not d.get('style') or str(item['style_id']) == d['style']) and (not d.get('size') or item['size'] == d['size'])
    lines = [line for line in data['lines'] if line['order_id'] in order_ids and line['status'] == 'válida' and matches_product(line)]
    product_filter = any(d.get(k) for k in PRODUCT_FILTERS)
    if product_filter:
        line_order_ids = {line['order_id'] for line in lines}
        orders = [o for o in orders if o['id'] in line_order_ids]
        order_ids = line_order_ids
    payments = [p for p in data['payments'] if p['order_id'] in order_ids and start <= p['date'] <= end]
    inventory = [u for u in data['inventory'] if matches_product(u) and (not d.get('center') or u['center'] == d['center']) and (not d.get('inventory_status') or u['status'] == d['inventory_status'])]
    return orders, lines, payments, inventory, product_filter


def summarize(data, start, end, modality=None, dimensions=None, time_grain='month'):
    orders, lines, payments, inventory, product_filter = select_data(data, start, end, modality, dimensions)
    styles = {s['id']: s for s in data['styles']}
    customers = {c['id']: c for c in data['customers']}
    series = defaultdict(lambda: {'revenue': 0, 'orders': 0, 'customers': set()})
    def period(value):
        if time_grain == 'year':
            return value[:4]
        if time_grain == 'quarter':
            return f"{value[:4]}-Q{(int(value[5:7]) - 1) // 3 + 1}"
        return value if time_grain == 'day' else value[:7]
    for order in orders:
        row = series[period(order['date'])]
        row['orders'] += 1
        row['customers'].add(order['customer_id'])
    for payment in payments:
        if payment['status'] == 'completado':
            series[period(payment['date'])]['revenue'] += payment['amount_cents'] * (-1 if payment['kind'] == 'reembolso' else 1)
    freq = Counter(o['customer_id'] for o in orders)
    def ranked(counter):
        return [{'label': str(k), 'value': v} for k, v in counter.most_common(10)]
    # A payment belongs to an order, not an individual product. Never attribute it
    # to a designer/style/size without a validated allocation rule.
    revenue = None if product_filter else net_cents(payments) / 100
    states = Counter(u['status'] for u in inventory)
    first_orders = {}
    for order in data['orders']:
        first_orders[order['customer_id']] = min(first_orders.get(order['customer_id'], order['date']), order['date'])
    new_clients = sum(start <= first_orders[c] <= end for c in freq)
    return {'metrics': {'revenue': revenue, 'orders': len(orders), 'customers': len(freq), 'garments': len(lines), 'available': states['Disponible'], 'availability_rate': states['Disponible'] / len(inventory) * 100 if inventory else None, 'inventory_total': len(inventory), 'reserved': states['Reservada'], 'transit': states['En tránsito'], 'cleaning': states['Limpieza'], 'sold': states['Vendida'], 'retired': states['Retirada'], 'average_ticket': revenue / len(orders) if revenue is not None and orders else None, 'returning': sum(n >= 2 for n in freq.values()), 'new_customers': new_clients, 'frequency': len(orders) / len(freq) if freq else None},
            'monthly': [{'label': month, 'revenue': None if product_filter else item['revenue'] / 100, 'orders': item['orders'], 'customers': len(item['customers']), 'first_observed': sum(period(first_orders[c]) == month for c in item['customers']), 'previously_observed': sum(period(first_orders[c]) != month for c in item['customers'])} for month, item in sorted(series.items())],
            'modalities': ranked(Counter(o['modality'] for o in orders)), 'designers': ranked(Counter(styles[line['style_id']]['designer'] for line in lines)), 'styles': ranked(Counter(styles[line['style_id']]['name'] for line in lines)),
            'plans': ranked(Counter(o['plan'] or 'Sin plan asociado' for o in orders)), 'locations': ranked(Counter(customers[o['customer_id']]['city'] for o in orders)), 'states': ranked(Counter(customers[o['customer_id']].get('state', 'Sin estado') for o in orders)),
            'top_customers': ranked(Counter(f'Cliente {k:03}' for k in freq.elements())),
            'frequency_segments': [{'label': '1 pedido', 'value': sum(n == 1 for n in freq.values())}, {'label': '2–3 pedidos', 'value': sum(2 <= n <= 3 for n in freq.values())}, {'label': '4 o más pedidos', 'value': sum(n >= 4 for n in freq.values())}],
            'inventory_states': ranked(Counter(u['status'] for u in inventory)), 'inventory_centers': ranked(Counter(u['center'] for u in inventory)), 'inventory_sizes': ranked(Counter(u['size'] for u in inventory)),
            'inventory_styles': ranked(Counter(styles[u['style_id']]['name'] for u in inventory if u['status'] == 'Disponible')), 'inventory_designers': ranked(Counter(styles[u['style_id']]['designer'] for u in inventory if u['status'] == 'Disponible')),
            'payment_summary': [] if product_filter else [{'label': kind, 'value': sum(p['amount_cents'] for p in payments if p['kind'] == kind and p['status'] == 'completado') / 100} for kind in ('pago', 'reembolso')],
            'incompatible': ['revenue', 'average_ticket'] if product_filter else []}


def compare(data, start, end, modality=None, dimensions=None, comparison='previous', time_grain='month'):
    begin, finish = date.fromisoformat(start), date.fromisoformat(end)
    if comparison == 'year':
        def last_year(d):
            try:
                return d.replace(year=d.year - 1)
            except ValueError:
                return d.replace(year=d.year - 1, day=28)
        prev_start, prev_end = last_year(begin), last_year(finish)
    else:
        days = (finish - begin).days + 1
        prev_end = begin - timedelta(days=1)
        prev_start = prev_end - timedelta(days=days - 1)
    current = summarize(data, start, end, modality, dimensions, time_grain)
    previous = summarize(data, prev_start.isoformat(), prev_end.isoformat(), modality, dimensions, time_grain)
    # Coverage is determined by the declared dataset boundary, not by the last
    # observed order (a day with zero orders can still be covered).
    coverage_start = data.get('meta', {}).get('coverage_start', '2024-01-01')
    coverage_end = data.get('meta', {}).get('as_of')
    current_covered = bool(coverage_end and start >= coverage_start and end <= coverage_end)
    comparable = bool(current_covered and prev_start.isoformat() >= coverage_start and prev_end.isoformat() <= coverage_end)
    current['comparison'] = {k: ((v - previous['metrics'][k]) / previous['metrics'][k] * 100 if comparable and previous['metrics'][k] not in (0, None) and v is not None else None) for k, v in current['metrics'].items() if k not in SNAPSHOT_METRICS}
    current['previous_period'] = {'start': prev_start.isoformat(), 'end': prev_end.isoformat(), 'kind': comparison, 'covered': comparable}
    current['current_period_covered'] = current_covered
    if not current_covered:
        # Unknown coverage is not equivalent to zero business activity.
        for key in current['metrics']:
            if key not in SNAPSHOT_METRICS:
                current['metrics'][key] = None
        for key in ('monthly', 'modalities', 'designers', 'styles', 'plans', 'locations', 'states', 'top_customers', 'frequency_segments', 'payment_summary'):
            current[key] = []
    return current
