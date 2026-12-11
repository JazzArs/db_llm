from pydantic import BaseModel, Field


class LossRecord(BaseModel):
    """Контракт для записи одного шага обучения."""
    experiment_id: str = Field(..., description="ID эксперимента")
    step: int = Field(..., ge=0, description="Номер шага")
    loss: float = Field(..., ge=0, description="Значение loss")