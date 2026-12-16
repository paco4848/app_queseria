from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field

class BatchCreate(BaseModel):
    variety_id: int
    total_weight_kg: float = Field(..., gt=0, description="El peso debe ser mayor a 0")
    milk_liters_used: float = Field(..., gt=0, description="La leche debe ser mayor a 0")
    quantity_units: int = Field(..., gt=0, description="Las unidades deben ser mayores a 0")
    production_date: Optional[datetime] = None

class BatchUpdate(BaseModel):
    variety_id: Optional[int] = None
    total_weight_kg: Optional[float] = Field(None, ge=0, description="Permite 0 o mayor")
    milk_liters_used: Optional[float] = Field(None, gt=0)
    quantity_units: Optional[int] = Field(None, gt=0)
    production_date: Optional[datetime] = None

class BatchResponse(BaseModel):
    id: int
    variety_id: int
    total_weight_kg: float
    milk_liters_used: float
    quantity_units: int
    production_date: Optional[datetime] = None

    class Config:
        from_attributes = True