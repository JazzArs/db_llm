from fastapi import APIRouter
from app.models import LLMModel
from app.database import get_arango_db

router = APIRouter(prefix="/models", tags=["Языковые модели"])


@router.post("", summary="Добавить модель")
def create_model(model: LLMModel):
    db = get_arango_db()
    doc = model.model_dump()
    result = db.collection('models').insert(doc)

    return {"_key": result["_key"], "message": "Модель создана"}


@router.get("/", summary="Получить список моделей")
def get_models():
    db = get_arango_db()
    cursor = db.collection('models').all()

    res = []
    for doc in cursor:
        doc.pop('_id', None)
        doc.pop('_rev', None)
        res.append(doc)

    return res