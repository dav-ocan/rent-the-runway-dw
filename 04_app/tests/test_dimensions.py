from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_product_filter_never_attributes_revenue():
    response = client.get('/api/v1/overview', params={'designer': 'Diseñador 01'})
    assert response.status_code == 200
    data = response.json()['data']
    assert data['metrics']['orders'] > 0 and data['metrics']['garments'] > 0
    assert data['metrics']['revenue'] is None and data['metrics']['average_ticket'] is None
    assert client.get('/api/v1/explorer', params={'dataset': 'payments', 'designer': 'Diseñador 01'}).status_code == 422


def test_filter_scope_and_validation():
    total = client.get('/api/v1/overview').json()['data']['metrics']
    plan = client.get('/api/v1/overview', params={'plan': 'Essential'}).json()['data']['metrics']
    center = client.get('/api/v1/overview', params={'center': 'Texas'}).json()['data']['metrics']
    assert 0 < plan['orders'] < total['orders'] and plan['inventory_total'] == total['inventory_total']
    assert center['orders'] == total['orders'] and 0 < center['inventory_total'] < total['inventory_total']
    assert client.get('/api/v1/overview', params={'size': 'gigante'}).status_code == 422


def test_comparison_and_columns_export():
    data = client.get('/api/v1/overview', params={'start': '2026-01-01', 'end': '2026-03-31', 'comparison': 'year', 'time_grain': 'quarter'}).json()['data']
    assert data['previous_period']['start'] == '2025-01-01'
    assert data['previous_period']['end'] == '2025-03-31'
    assert data['monthly'][0]['label'] == '2026-Q1'
    response = client.get('/api/v1/explorer/export', params={'dataset': 'orders', 'columns': 'id,date', 'end': '2024-01-31'})
    assert response.status_code == 200 and response.text.lstrip('\ufeff').splitlines()[0] == 'id,date'
    assert client.get('/api/v1/explorer', params={'columns': 'id,password'}).status_code == 422


def test_empty_period_has_no_division_error():
    data = client.get('/api/v1/overview', params={'start': '2030-01-01', 'end': '2030-01-31'}).json()['data']
    assert data['metrics']['orders'] is None and data['metrics']['average_ticket'] is None
    assert data['comparison']['orders'] is None


def test_year_quarter_and_day_series():
    client_data = client.get('/api/v1/customers?start=2025-01-01&end=2025-12-31&time_grain=year').json()['data']
    assert client_data['monthly'][0]['label'] == '2025'
    assert all(r['first_observed'] + r['previously_observed'] == r['customers'] for r in client_data['monthly'])
    days = client.get('/api/v1/commercial?start=2025-01-01&end=2025-01-31&time_grain=day').json()['data']['monthly']
    assert all(len(row['label']) == 10 for row in days)
