"""Connectivity check only; does not integrate or alter the warehouse."""
import sys
from sqlalchemy import create_engine, text
from sqlalchemy.engine import make_url
from app.core.config import settings


def connection_options(raw_url):
    """Require encrypted remote connections; allow a local PostgreSQL without TLS."""
    url = make_url(raw_url)
    if url.drivername not in ('postgresql', 'postgresql+psycopg'):
        raise ValueError('Se requiere una URL PostgreSQL con Psycopg.')
    url = url.set(drivername='postgresql+psycopg')
    local = (url.host or '').lower() in ('localhost', '127.0.0.1', '::1')
    sslmode = url.query.get('sslmode', 'require')
    allowed = ('disable', 'prefer', 'require', 'verify-ca', 'verify-full') if local else ('require', 'verify-ca', 'verify-full')
    if sslmode not in allowed:
        raise ValueError('La configuración TLS no está permitida para esta conexión.')
    return url, {'connect_timeout': 5, 'sslmode': sslmode, 'options': '-c statement_timeout=5000 -c default_transaction_read_only=on'}


def main():
    if not settings.database_url:
        print('DATABASE_URL no está configurada.')
        return 1
    try:
        url, connect_args = connection_options(settings.database_url)
        engine = create_engine(url, pool_pre_ping=True, pool_size=1, max_overflow=0, connect_args=connect_args, hide_parameters=True)
        with engine.connect() as connection:
            connection.execute(text('SELECT 1'))
        engine.dispose()
        print('Conexión disponible. Falta validar esquema y permisos de solo lectura del usuario.')
        return 0
    except Exception:
        print('No se pudo validar la conexión. Verifique la configuración y TLS sin compartir credenciales.')
        return 1


if __name__ == '__main__':
    sys.exit(main())
