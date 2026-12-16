"""
Роутер экспериментов.
"""

from fastapi import APIRouter, HTTPException

from app.models import Experiment
from app.database import get_arango_db

router = APIRouter(prefix="/experiments", tags=["Характеристики экспериментов (ArangoDB)"])


@router.post("", summary="Создать эксперимент")
def create_experiment(exp: Experiment):
    db = get_arango_db()
    doc = exp.model_dump(exclude_none=True)
    result = db.collection('experiments').insert(doc)
    return {"_key": result["_key"], "message": "Эксперимент создан"}


@router.get("/", summary="Получить список экспериментов")
def get_experiments():
    db = get_arango_db()
    cursor = db.collection('experiments').all()
    res = []
    for doc in cursor:
        doc.pop('_id', None)
        doc.pop('_rev', None)
        res.append(doc)
    return res


@router.get("/{exp_id}", summary="Получить эксперимент по идентификатору")
def get_experiment(exp_id: str):
    db = get_arango_db()
    doc = db.collection('experiments').get(exp_id)
    if not doc:
        raise HTTPException(status_code=404, detail="Эксперимент не найден")

    doc.pop('_id', None)
    doc.pop('_rev', None)
    return doc


@router.post("/{exp_id}/fork/{parent_id}", summary="Создать форк эксперимента")
def create_fork(exp_id: str, parent_id: str):
    db = get_arango_db()
    experiments = db.collection('experiments')

    if not experiments.has(exp_id):
        raise HTTPException(status_code=404, detail="Эксперимент не найден")
    if not experiments.has(parent_id):
        raise HTTPException(status_code=404, detail="Родительский эксперимент не найден")

    edge = {
        "_from": f"experiments/{exp_id}",
        "_to": f"experiments/{parent_id}",
        "fork_type": "prompt_variation",
        "created_at": "2026-12-11",
    }
    result = db.collection('forked_from').insert(edge)
    return {"_key": result["_key"], "message": "Форк создан"}


@router.get("/{exp_id}/history", summary="Цепочка форков (обход графа)")
def get_history(exp_id: str):
    db = get_arango_db()
    if not db.collection('experiments').has(exp_id):
        raise HTTPException(status_code=404, detail="Эксперимент не найден")

    query = """
    FOR v, e IN 1..10 INBOUND CONCAT('experiments/', @exp_id) forked_from
        RETURN {
            "experiment": v,
            "fork_type": e.fork_type,
            "created_at": e.created_at
        }
    """
    cursor = db.aql.execute(query, bind_vars={'exp_id': exp_id})
    return list(cursor)