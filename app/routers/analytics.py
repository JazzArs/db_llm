"""
Роутер аналитики инференса (ClickHouse).
"""

from fastapi import APIRouter

from app.models import InferenceLog
from app.database import get_clickhouse_client

router = APIRouter(prefix="/analytics", tags=["Analytics (ClickHouse)"])


@router.post("/log", summary="Записать лог инференса")
def write_log(log: InferenceLog):
    client = get_clickhouse_client()
    data = log.model_dump()
    client.insert(
        "inference_logs",
        [list(data.values())],
        column_names=list(data.keys()),
    )
    return {"message": "Лог записан"}


@router.get("/stats", summary="Статистика по моделям")
def get_stats():
    client = get_clickhouse_client()
    query = """
    SELECT
        model,
        count() AS total_requests,
        avg(prompt_tokens + completion_tokens) AS avg_tokens,
        avg(latency_ms) AS avg_latency_ms
    FROM inference_logs
    GROUP BY model
    ORDER BY total_requests DESC
    """
    result = client.query(query)
    columns = result.column_names
    return [dict(zip(columns, row)) for row in result.result_rows]
