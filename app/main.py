from fastapi import FastAPI
#from app.routers import training, experiments
from app.database import get_clickhouse_client
from app.models import LossRecord


app = FastAPI(
    title="LLM Research Lab API",
    description="Бэкенд для платформы исследований языковых моделей",
    version="0.4.0",
)

@app.get("/health", tags=["System"])
async def health_check():
    return {"status": "ok", "service": "llm-lab-api"}


@app.get("/", tags=["Root"])
def root():
    return {
        "service": "LLM Research Lab",
        "databases": {
            "clickhouse": "OLAP — логи инференса",
            "arangodb": "Document + Graph — конфигурации экспериментов и связи форков",
        },
    }

@app.get("/read_info", tags=["Files"])
async def read_info():
    with open('app/data/info.txt', 'r', encoding='utf-8') as f:
        content = f.read()
    return {"status": "ok", "info": content}

@app.post("/add_info", tags=["Files"])
async def add_info(record):
    with open('app/data/info.txt', 'a', encoding='utf-8') as f:
        f.write(record + "\n")
    return {"status": "ok", "service": f"Done, {record}!"}

@app.post("/add_info/{index}", tags=["Files"])
async def add_info(index, record):
    with open('app/data/info.txt', 'a', encoding='utf-8') as f:
        f.write(f"{index}. {record}\n")
    return {"status": "ok", "service": f"Done, {record}!"}

@app.post("/loss", tags=["clickhouse"])
async def log_loss(record: LossRecord, tags=["clickhouse"]):
    """Запись одного шага обучения."""
    client = get_clickhouse_client()
    client.insert(
        "training_loss",
        [[record.experiment_id, record.step, record.loss]],
        column_names=["experiment_id", "step", "loss"],
    )
    return {"status": "logged"}


@app.get("/experiments/{experiment_id}/loss", tags=["clickhouse"])
async def get_loss_curve(experiment_id):
    """Loss-кривая для эксперимента."""
    client = get_clickhouse_client()
    result = client.query(
        "SELECT step, loss FROM training_loss "
        "WHERE experiment_id = %(id)s ORDER BY step",
        parameters={"id": experiment_id},
    )
    return [{"step": row[0], "loss": row[1]} for row in result.result_rows]

@app.get("/experiments", tags=["clickhouse"])
async def get_experiment_ids():
    """Различные идентификаторы экспериментов."""
    client = get_clickhouse_client()
    result = client.query(
        "SELECT DISTINCT experiment_id FROM training_loss",
    )
    return [{"experiment_id": row[0]} for row in result.result_rows]
