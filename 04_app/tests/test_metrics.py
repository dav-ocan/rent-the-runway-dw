from app.services.analytics import summarize, net_cents
from scripts.generate_demo_data import generate


def test_payment_grain_and_refund():
    data = {'orders': [{'id': 1, 'date': '2026-01-01', 'customer_id': 1, 'modality': 'Compra', 'plan': None}, {'id': 2, 'date': '2026-01-02', 'customer_id': 1, 'modality': 'Compra', 'plan': None}], 'payments': [{'order_id': 1, 'date': '2026-01-01', 'amount_cents': 10000, 'kind': 'pago', 'status': 'completado'}, {'order_id': 2, 'date': '2026-01-02', 'amount_cents': 15000, 'kind': 'pago', 'status': 'completado'}, {'order_id': 2, 'date': '2026-01-02', 'amount_cents': 2000, 'kind': 'reembolso', 'status': 'completado'}, {'order_id': 1, 'date': '2026-01-01', 'amount_cents': 99999, 'kind': 'pago', 'status': 'pendiente'}], 'lines': [{'order_id': 1, 'style_id': 1, 'status': 'válida'}, {'order_id': 1, 'style_id': 1, 'status': 'válida'}, {'order_id': 2, 'style_id': 1, 'status': 'válida'}], 'styles': [{'id': 1, 'name': 'Estilo', 'designer': 'Diseñador'}], 'customers': [{'id': 1, 'city': 'Miami'}], 'inventory': []}
    result = summarize(data, '2026-01-01', '2026-01-31')
    assert net_cents(data['payments'][:2]) == 25000
    assert result['metrics']['revenue'] == 230
    assert result['metrics']['orders'] == 2 and result['metrics']['customers'] == 1
    assert result['metrics']['garments'] == 3 and result['metrics']['returning'] == 1


def test_demo_reproducible_and_related():
    data = generate()
    assert data == generate()
    assert [len(data[k]) for k in ('customers', 'styles', 'orders', 'lines', 'payments', 'inventory')] == [500, 100, 2000, 5000, 2500, 600]
    assert {row['order_id'] for row in data['lines']} <= {row['id'] for row in data['orders']}
