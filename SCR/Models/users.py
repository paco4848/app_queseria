from sqlalchemy import Column, Integer, String, Boolean
from SCR.Db.Session import Base

class User(Base):
    """
    Modelo de Usuario (Secretarias/Personal Administrativo): 
    Mantiene la seguridad y permite auditar quién genera las operaciones.
    """
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(100), nullable=False)       # Nombre y apellido de la secretaria
    hashed_password = Column(String(255), nullable=False)   # Contraseña segura encriptada (hash)
    is_active = Column(Boolean, default=True, nullable=False) # Estado del usuario (permite dar de baja sin borrar registros)