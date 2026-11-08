from datetime import datetime
from pydantic import BaseModel, Field

class BatchBase(BaseModel):
    total_weight_kg: float = Field(..., gt=0, example=120.5, description="Peso total inicial del lote en kg")
    milk_liters_used: float = Field(..., gt=0, example=1000.0, description="Litros de leche utilizados para la producción")
    quantity_units: int = Field(..., gt=0, example=30, description="Cantidad de hormas producidas")

class BatchCreate(BatchBase):
    variety_id: int = Field(..., example=1, description="ID de la variedad de queso elaborada")

class BatchResponse(BatchBase):
    id: int
    variety_id: int
    production_date: datetime

    class Config:
        from_attributes = True