from fastapi import APIRouter
from app.models import LossRecord, RecallRecord
from app.database import get_clickhouse_client, get_arango_db

router = APIRouter(prefix="/training", tags=["Журнал функций потерь (ClickHouse)"])

@router.post("/loss", summary="Сохранить значение функции потерь")
async def log_loss(record: LossRecord):
    """Запись одного шага обучения."""
    client = get_clickhouse_client()
    client.insert(
        "training_loss",
        [[record.experiment_id, record.step, record.loss]],
        column_names=["experiment_id", "step", "loss"],
    )
    return {"status": "logged"}


@router.get("/experiments/{experiment_id}/loss", summary="Получить результаты эксперимента")
async def get_loss_curve(experiment_id):
    """Loss-кривая для эксперимента."""
    client = get_clickhouse_client()
    result = client.query(
        "SELECT step, loss FROM training_loss "
        "WHERE experiment_id = %(id)s ORDER BY step",
        parameters={"id": experiment_id},
    )
    return [{"step": row[0], "loss": row[1]} for row in result.result_rows]

@router.get("/experiments", summary="Получить идентификаторы экспериментов")
async def get_experiment_ids():
    """Различные идентификаторы экспериментов."""
    client = get_clickhouse_client()
    result = client.query(
        "SELECT DISTINCT experiment_id FROM training_loss",
    )
    return [{"experiment_id": row[0]} for row in result.result_rows]


@router.get("/experiments/{experiment_id}/min-loss", summary="Получить минимальное значение loss")
async def get_min_loss(experiment_id: str):
    client = get_clickhouse_client()

    result = client.query(
        "SELECT min(loss) FROM training_loss "
        "WHERE experiment_id = %(id)s",
        parameters={"id": experiment_id},
    )

    return {"min_loss": result.result_rows[0][0]}



@router.post("/recall", summary="Сохранить значение Recall")
async def log_recall(record: RecallRecord):
    db = get_arango_db()

    result = db.aql.execute(
        "FOR exp IN experiments "
        "FILTER exp.researcher == @researcher "
        "RETURN exp",
        bind_vars={"researcher": record.researcher}
    )

    if not list(result):
        return {"status": "researcher not found"}

    client = get_clickhouse_client()

    client.insert(
        "training_recall",
        [[record.experiment_id, record.step, record.recall]],
        column_names=["experiment_id", "step", "recall"],
    )

    return {"status": "logged"}

@router.get("/experiments/{experiment_id}/recall", summary="Получить значение Recall")
async def get_recalls(experiment_id: str):
    client = get_clickhouse_client()

    result = client.query(
        "select step, recall from training_recall "
        "where experiment_id = %(id)s order by step",
        parameters = {"id": experiment_id}
    )

    return [{"step": row[0], "recall": row[1]} for row in result.result_rows]
