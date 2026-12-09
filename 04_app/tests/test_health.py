from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_health_and_pages():
    assert client.get('/health').json() == {'status': 'ok'}
    assert client.get('/ready').status_code == 200
    for route in ('/', '/commercial', '/customers', '/inventory', '/explorer', '/methodology'):
        assert client.get(route).status_code == 200


def test_filters_and_export():
    assert client.get('/api/v1/overview?start=2026-02-01&end=2026-01-01').status_code == 422
    assert client.get('/api/v1/overview?modality=otro').status_code == 422
    result = client.get('/api/v1/explorer?dataset=orders&page=2&page_size=5').json()['data']
    assert len(result['rows']) == 5 and result['total'] == 2000
    assert client.get('/api/v1/explorer?sort=password').status_code == 422
    response = client.get('/api/v1/explorer/export?dataset=orders&start=2024-01-01&end=2024-01-31')
    assert response.status_code == 200 and 'text/csv' in response.headers['content-type']


def test_warehouse_unavailable_without_demo_fallback(monkeypatch):
    import app.main as main
    from app.repositories.warehouse import WarehouseRepository
    monkeypatch.setattr(main.settings, 'database_url', '')
    monkeypatch.setattr(main, 'repo', WarehouseRepository())
    assert client.get('/health').status_code == 200
    assert client.get('/ready').status_code == 503
    assert client.get('/api/v1/overview').status_code == 503
