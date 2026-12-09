from fastapi.testclient import TestClient
import app.main as main
from app.repositories.demo import DemoRepository


def test_api_delegates_bounded_pages_to_repository(monkeypatch):
    class SpyRepository(DemoRepository):
        seen = None
        def explore(self, dataset, start, end, modality, dimensions, search, sort, direction, offset, limit):
            self.seen = (offset, limit)
            return super().explore(dataset, start, end, modality, dimensions, search, sort, direction, offset, limit)
    spy = SpyRepository()
    monkeypatch.setattr(main, 'repo', spy)
    response = TestClient(main.app).get('/api/v1/explorer?page=3&page_size=7&state=CA')
    assert response.status_code == 200 and spy.seen == (14, 7)
    assert response.json()['data']['total'] > 0


def test_customer_series_has_consistent_categories():
    response = TestClient(main.app).get('/api/v1/customers?time_grain=month')
    assert response.status_code == 200
    for row in response.json()['data']['monthly']:
        assert row['first_observed'] + row['previously_observed'] == row['customers']


def test_csv_neutralizes_formulas_and_indicates_limit(monkeypatch):
    class ExampleRepository(DemoRepository):
        def explore(self, *args, **kwargs):
            return [{'id': 1, 'city': ' =1+1'}], 10001
    monkeypatch.setattr(main, 'repo', ExampleRepository())
    response = TestClient(main.app).get('/api/v1/explorer/export?dataset=customers&columns=city')
    assert response.status_code == 200
    assert response.text.lstrip('\ufeff').splitlines()[1] == "' =1+1"
    assert response.headers['x-export-truncated'] == 'true'
