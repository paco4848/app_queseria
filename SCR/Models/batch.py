from datetime import datetime
from sqlalchemy import Column, Integer, Float, DateTime, ForeignKey, CheckConstraint
from sqlalchemy.orm import relationship
from SCR.Db.Session import Base

class Batch(Base):
    """
    Modelo de Lotes (Clase Queso): Registra la producción física en cava.
    """
    __tablename__ = "batches"

    id = Column(Integer, primary_key=True, index=True)
    variety_id = Column(Integer, ForeignKey("cheese_varieties.id"), nullable=False)
    
    total_weight_kg = Column(Float, nullable=False)                          # Peso total del lote en kg
    production_date = Column(DateTime, default=datetime.utcnow, nullable=False) # Fecha de realización (por defecto la actual)
    milk_liters_used = Column(Float, nullable=False)                         # Litros de leche utilizados
    quantity_units = Column(Integer, nullable=False)                         # Cantidad de hormas / unidades producidas

    # Restricciones de integridad matemática en la base de datos (evita valores <= 0)
    __table_args__ = (
        CheckConstraint('total_weight_kg > 0', name='check_total_weight_positive'),
        CheckConstraint('milk_liters_used > 0', name='check_milk_liters_positive'),
        CheckConstraint('quantity_units > 0', name='check_quantity_units_positive'),
    )

    # Relación con la variedad a la que pertenece este lote
    variety = relationship("CheeseVariety", back_populates="batches")

