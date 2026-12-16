"""
Модуль подключений к БД.
Стиль: простые функции-фабрики + env-переменные.
Инициализация БД (создание коллекций) — через init_db.py.
"""

import os
import clickhouse_connect
from arango import ArangoClient


def get_clickhouse_client():
    """Клиент ClickHouse. Хост 'clickhouse' резолвится Docker DNS."""
    return clickhouse_connect.get_client(
        host=os.getenv("CLICKHOUSE_HOST", "clickhouse"),
        port=int(os.getenv("CLICKHOUSE_PORT", 8123)),
        database=os.getenv("CLICKHOUSE_DB", "llm_lab"),
    )

def get_arango_db():
    """Подключение к рабочей БД ArangoDB.
    
    Возвращает объект Database, через который получаем коллекции:
        db = get_arango_db()
        db.collection('experiments').insert({...})
    
    Хост 'arangodb' резолвится Docker DNS.
    """
    client = ArangoClient(hosts=os.getenv("ARANGO_HOST", "http://arangodb:8529"))
    return client.db(
        name=os.getenv("ARANGO_DB", "llm_lab"),
        username=os.getenv("ARANGO_USER", "root"),
        password=os.getenv("ARANGO_PASSWORD", "rootpassword"),
    )

def get_arango_system_db():
    """Подключение к системной БД ArangoDB (_system).
    
    Используется только в init_db.py для создания рабочей БД.
    """
    client = ArangoClient(hosts=os.getenv("ARANGO_HOST", "http://arangodb:8529"))
    return client.db(
        name="_system",
        username=os.getenv("ARANGO_USER", "root"),
        password=os.getenv("ARANGO_PASSWORD", "rootpassword"),
    )
