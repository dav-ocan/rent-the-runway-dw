"""Datasets with known results: acceptance cases for later DW comparison."""
from app.services.analytics import compare, summarize


def sample():
    return {'meta': {'coverage_start': '2025-01-01', 'as_of': '2026-12-31'},
            'orders': [{'id': 1, 'date': '2026-01-10', 'customer_id': 1, 'modality': 'Compra', 'plan': None}, {'id': 2, 'date': '2026-01-11', 'customer_id': 1, 'modality': 'Compra', 'plan': None}],
            'lines': [{'order_id': 1, 'style_id': 1, 'size': 'M', 'status': 'válida'}, {'order_id': 1, 'style_id': 1, 'size': 'M', 'status': 'válida'}, {'order_id': 2, 'style_id': 1, 'size': 'M', 'status': 'válida'}],
            'payments': [{'order_id': 1, 'date': '2026-01-10', 'amount_cents': 10000, 'kind': 'pago', 'status': 'completado'}, {'order_id': 2, 'date': '2026-01-11', 'amount_cents': 15000, 'kind': 'pago', 'status': 'completado'}, {'order_id': 2, 'date': '2026-01-11', 'amount_cents': 2000, 'kind': 'reembolso', 'status': 'completado'}, {'order_id': 1, 'date': '2026-01-10', 'amount_cents': 9000, 'kind': 'pago', 'status': 'pendiente'}],
            'customers': [{'id': 1, 'city': 'Miami', 'state': 'FL'}], 'styles': [{'id': 1, 'name': 'Estilo 001', 'designer': 'Diseñador 01'}],
            'inventory': [{'id': 1, 'style_id': 1, 'size': 'M', 'center': 'Texas', 'status': 'Disponible'}, {'id': 2, 'style_id': 1, 'size': 'M', 'center': 'Texas', 'status': 'Disponible'}, {'id': 3, 'style_id': 1, 'size': 'M', 'center': 'Texas', 'status': 'Limpieza'}, {'id': 4, 'style_id': 1, 'size': 'S', 'center': 'Texas', 'status': 'Retirada'}]}


def test_known_values_and_inventory_snapshot():
    result = summarize(sample(), '2026-01-01', '2026-01-31')
    metrics = result['metrics']
    assert (metrics['revenue'], metrics['orders'], metrics['customers'], metrics['garments']) == (230, 2, 1, 3)
    assert metrics['average_ticket'] == 115 and metrics['returning'] == 1
    assert metrics['inventory_total'] == 4 and metrics['available'] == 2 and metrics['availability_rate'] == 50
    assert summarize(sample(), '2030-01-01', '2030-01-31')['metrics']['availability_rate'] == 50


def test_product_filter_and_empty_inventory():
    metrics = summarize(sample(), '2026-01-01', '2026-01-31', dimensions={'designer': 'Diseñador 01'})['metrics']
    assert metrics['orders'] == 2 and metrics['garments'] == 3 and metrics['revenue'] is None
    assert summarize(sample(), '2026-01-01', '2026-01-31', dimensions={'size': 'XL'})['metrics']['availability_rate'] is None


def test_comparison_rejects_missing_coverage_and_zero_baseline():
    data = sample()
    missing = compare(data, '2027-01-01', '2027-01-31', comparison='year')
    assert missing['previous_period']['covered'] is False and missing['comparison']['revenue'] is None and missing['metrics']['orders'] is None
    zero = compare(data, '2026-01-01', '2026-01-31', comparison='year')
    assert zero['previous_period']['covered'] is True and zero['comparison']['revenue'] is None
