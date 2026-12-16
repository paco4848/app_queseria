from typing import Optional
from pydantic import BaseModel, Field

class CheeseVarietyCreate(BaseModel):
    name: str
    description: Optional[str] = None
    price_per_kg: float = Field(..., ge=0, description="Precio de lista por kilo")

class CheeseVarietyUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    price_per_kg: Optional[float] = Field(None, ge=0)

class CheeseVarietyResponse(BaseModel):
    id: int
    name: str
    description: Optional[str] = None
    price_per_kg: float

    class Config:
        from_attributes = True