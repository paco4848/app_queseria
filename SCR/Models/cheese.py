from sqlalchemy import Column, Integer, String, Float, ForeignKey, CheckConstraint
from sqlalchemy.orm import relationship
from SCR.Db.Session import Base

class CheeseVariety(Base):
    """
    Modelo que representa las variedades de queso de la quesería.
    Ej: Sardo, Mozzarella, Tybo, Cremoso.
    """
    __tablename__ = "cheese_varieties"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(50), unique=True, index=True, nullable=False)  # Nombre único y optimizado con índice
    description = Column(String(255), nullable=True)                  # Descripción opcional

    # Relación uno a muchos con los lotes de producción (si se borra la variedad, se eliminan sus lotes en cascada)
    batches = relationship("Batch", back_populates="variety", cascade="all, delete-orphan")
    
    # Relación uno a uno con el precio actual por kilo
    price_per_kg = relationship("PricePerKg", back_populates="variety", uselist=False, cascade="all, delete-orphan")


class PricePerKg(Base):
    """
    Modelo que define el precio actual por kilo para cada variedad de queso.
    """
    __tablename__ = "prices_per_kg"

    id = Column(Integer, primary_key=True, index=True)
    variety_id = Column(Integer, ForeignKey("cheese_varieties.id"), nullable=False, unique=True) # unique=True fuerza relación 1 a 1 estricta
    price = Column(Float, nullable=False)

    # Restricción a nivel de base de datos para evitar precios negativos o en cero
    __table_args__ = (
        CheckConstraint('price > 0', name='check_price_positive'),
    )

    # Relación inversa con la variedad
    variety = relationship("CheeseVariety", back_populates="price_per_kg")