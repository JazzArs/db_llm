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