"""Pruebas de integración optativas contra el DW configurado y poblado."""
import os
import pytest

pytestmark = pytest.mark.skipif(os.getenv('RUN_WAREHOUSE_TESTS') != '1', reason='Requiere DW de pruebas configurado')


def test_endpoints_y_conciliacion():
    from fastapi.testclient import TestClient
    from sqlalchemy import create_engine, text
    from app.core.config import settings
    from app.main import app
    assert settings.data_mode == 'warehouse'
    engine = create_engine(settings.database_url)
    with engine.connect() as c:
        orders = c.execute(text("SELECT count(*) FROM dw_v2.hecho_pedido WHERE fecha_creacion BETWEEN DATE '2024-01-01' AND DATE '2026-12-01'")).scalar_one()
        lines = c.execute(text("SELECT count(*) FROM dw_v2.hecho_linea_pedido WHERE fecha_creacion BETWEEN DATE '2024-01-01' AND DATE '2026-12-01'")).scalar_one()
        payments = c.execute(text("SELECT sum(monto_reconocido) FROM dw_v2.hecho_pago WHERE estado='completado' AND fecha_pago BETWEEN DATE '2024-01-01' AND DATE '2026-12-01'")).scalar_one()
        available = c.execute(text("SELECT count(*) FROM analytics_v2.inventario_ultimo_snapshot WHERE estado='disponible'")).scalar_one()
    client=TestClient(app)
    args={'start':'2024-01-01','end':'2026-12-01'}
    for name in ('overview','commercial','customers','inventory'):
        response=client.get('/api/v1/'+name,params=args)
        assert response.status_code == 200
        metrics=response.json()['data']['metrics']
        assert metrics['orders']==orders and metrics['garments']==lines
        assert metrics['revenue']==float(payments) and metrics['available']==available
    options=client.get('/api/v1/filters').json()['data']['dimensions']
    designer=options['designer'][0]
    filtered=client.get('/api/v1/overview',params={**args,'designer':designer})
    assert filtered.status_code == 200 and filtered.json()['data']['metrics']['revenue'] is None
    category=options['category'][0]['value']
    with engine.connect() as c:
        expected=c.execute(text("SELECT count(*) FROM dw_v2.hecho_linea_pedido l JOIN dw_v2.dim_prenda p ON p.id_talla=l.id_talla WHERE l.fecha_creacion BETWEEN DATE '2024-01-01' AND DATE '2026-12-01' AND EXISTS (SELECT 1 FROM dw_v2.puente_estilo_categoria b WHERE b.id_estilo=p.id_estilo AND b.id_categoria=:category)"),{'category':int(category)}).scalar_one()
    filtered=client.get('/api/v1/commercial',params={**args,'category':category})
    assert filtered.status_code==200 and filtered.json()['data']['metrics']['garments']==expected
    assert filtered.json()['data']['metrics']['revenue'] is None
    for dataset in ('orders','lines','payments','customers','inventory'):
        response=client.get('/api/v1/explorer',params={**args,'dataset':dataset,'page_size':5})
        assert response.status_code==200 and len(response.json()['data']['rows'])<=5
    assert client.get('/api/v1/explorer/export',params=args).status_code==200
