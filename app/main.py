from fastapi import FastAPI
#from app.routers import training, experiments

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