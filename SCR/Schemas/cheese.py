from pydantic import BaseModel, Field, confloat

class CheeseVarietyBase(BaseModel):
    name: str = Field(..., example="Sardo", description="Nombre de la variedad de queso")
    description: str | None = Field(None, example="Queso duro de estacionamiento", description="Descripción opcional")

class CheeseVarietyCreate(CheeseVarietyBase):
    """Esquema para crear una variedad (hereda todos los campos base)"""
    pass

class CheeseVarietyResponse(CheeseVarietyBase):
    """Esquema de respuesta al cliente (incluye el ID generado por la base de datos)"""
    id: int

    class Config:
        from_attributes = True  # Permite leer datos directamente desde modelos ORM de SQLAlchemy


class PricePerKgBase(BaseModel):
    price: float = Field(..., gt=0, example=4500.0, description="Precio por kilo, debe ser mayor a 0")

class PricePerKgCreate(PricePerKgBase):
    variety_id: int = Field(..., example=1, description="ID de la variedad de queso a la que aplica el precio")

class PricePerKgResponse(PricePerKgBase):
    id: int
    variety_id: int

    class Config:
        from_attributes = True