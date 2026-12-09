"""Generate a reproducible synthetic dataset for the application, not the OLTP."""
import json
import random
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def generate():
    rng = random.Random(20261202)
    plans = ['Essential', 'Signature', 'Unlimited']
    modalities = ['Suscripción', 'Alquiler único', 'Compra']
    cities = [('New York', 'NY'), ('Los Angeles', 'CA'), ('Chicago', 'IL'), ('Miami', 'FL'), ('Seattle', 'WA')]
    designers = [f'Diseñador {i:02}' for i in range(1, 21)]
    styles = [{'id': i, 'name': f'Estilo {i:03}', 'designer': designers[(i - 1) % 20], 'category': ['Vestido', 'Abrigo', 'Falda', 'Conjunto', 'Blusa'][(i - 1) % 5]} for i in range(1, 101)]
    customers = [{'id': i, 'city': cities[(i - 1) % 5][0], 'state': cities[(i - 1) % 5][1], 'plan': plans[(i - 1) % 3] if i <= 300 else None} for i in range(1, 501)]
    inventory = [{'id': i, 'style_id': (i - 1) % 100 + 1, 'size': ['XS', 'S', 'M', 'L', 'XL'][((i - 1) // 100 + i - 1) % 5], 'center': ['New Jersey', 'Texas', 'California'][(i - 1) % 3], 'status': rng.choices(['Disponible', 'Reservada', 'En tránsito', 'Limpieza', 'Vendida', 'Retirada'], [45, 14, 12, 15, 7, 7])[0], 'snapshot': '2026-11-30'} for i in range(1, 601)]
    orders, lines, payments = [], [], []
    start, end = date(2024, 1, 1), date(2026, 11, 30)
    for i in range(1, 2001):
        # Seasonal weighting raises demand in spring and during the holidays.
        while True:
            d = start + timedelta(days=rng.randrange((end - start).days + 1))
            if rng.random() < (0.85 if d.month in (4, 5, 6, 11, 12) else 0.58):
                break
        modality = rng.choices(modalities, [45, 35, 20])[0]
        customer = rng.choice(customers[:300] if modality == 'Suscripción' else customers)
        orders.append({'id': i, 'date': d.isoformat(), 'customer_id': customer['id'], 'modality': modality, 'plan': customer['plan'] if modality == 'Suscripción' else None})
        # Exactly 5,000 lines: half the orders have two, the other half three.
        for _ in range(2 + (i % 2)):
            unit = rng.choice(inventory)
            lines.append({'id': len(lines) + 1, 'order_id': i, 'style_id': unit['style_id'], 'size': unit['size'], 'quantity': 1, 'status': 'válida', 'backup_size': False})
        amount = rng.randrange(45, 351) * 100
        payments.append({'id': len(payments) + 1, 'order_id': i, 'customer_id': customer['id'], 'date': d.isoformat(), 'amount_cents': amount, 'kind': 'pago', 'status': 'completado'})
        if i <= 500:
            payments.append({'id': len(payments) + 1, 'order_id': i, 'customer_id': customer['id'], 'date': d.isoformat(), 'amount_cents': min(amount, rng.randrange(10, 41) * 100), 'kind': 'reembolso', 'status': 'completado'})
    subscriptions = [{'id': c['id'], 'customer_id': c['id'], 'plan': c['plan'], 'status': 'activa'} for c in customers if c['plan']]
    return {'meta': {'seed': 20261202, 'as_of': end.isoformat(), 'synthetic': True}, 'designers': designers, 'styles': styles, 'customers': customers, 'plans': plans, 'subscriptions': subscriptions, 'orders': orders, 'lines': lines, 'payments': payments, 'inventory': inventory}


if __name__ == '__main__':
    path = ROOT / 'data' / 'demo' / 'dataset.json'
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(generate(), ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
    print(f'Datos demo generados en {path}')
