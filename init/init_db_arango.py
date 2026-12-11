"""
Скрипт инициализации ArangoDB.
Запускается init-контейнером один раз при поднятии инфраструктуры.
Идемпотентен — можно запускать повторно.
"""
import os
from arango import ArangoClient

from arango.exceptions import DatabaseCreateError, CollectionCreateError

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

'''def get_arango_db():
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
    )'''

def init_arangodb() -> bool:
    sys_db = get_arango_system_db()

    # Создаем рабочую БД
    db_name = "llm_lab"
    if not sys_db.has_database(db_name):
        try:
            sys_db.create_database(db_name)
        except DatabaseCreateError as e:
            return False
    '''
    # Подключаемся к рабочей БД
    db = get_arango_db()

    # Document-коллекция (узлы графа)
    if not db.has_collection('experiments'):
        try:
            db.create_collection('experiments')
        except CollectionCreateError as e:
            return False

    # Edge-коллекция (рёбра графа)
    if not db.has_collection('forked_from'):
        try:
            db.create_collection('forked_from', edge=True)
        except CollectionCreateError as e:
            return False'''
    return True


if __name__ == "__main__":
    success = init_arangodb()
    exit(0 if success else 1)