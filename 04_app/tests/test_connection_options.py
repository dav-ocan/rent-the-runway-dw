import pytest
from scripts.validate_connection import connection_options


def test_local_backup_can_connect_without_tls():
    url, options = connection_options('postgresql://reader@127.0.0.1/rtr_dw_backup?sslmode=disable')
    assert url.drivername == 'postgresql+psycopg'
    assert options['sslmode'] == 'disable'
    assert 'default_transaction_read_only=on' in options['options']


def test_remote_requires_tls():
    _, options = connection_options('postgresql://reader@remote.example/db')
    assert options['sslmode'] == 'require'
    with pytest.raises(ValueError):
        connection_options('postgresql://reader@remote.example/db?sslmode=disable')
