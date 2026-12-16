from sqlalchemy import Column, Integer, String, Float
from sqlalchemy.orm import relationship
from SCR.Db.Base import Base

class CheeseVariety(Base):
    __tablename__ = "cheese_varieties"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, index=True, nullable=False)
    description = Column(String, nullable=True)
    price_per_kg = Column(Float, nullable=False, default=0.0)

    batches = relationship("Batch", back_populates="variety", cascade="all, delete-orphan")