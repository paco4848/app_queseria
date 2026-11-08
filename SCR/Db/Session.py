from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

DB = "sqlite:///./Quesos.db"

# connect_args es necesario en SQLite para permitir múltiples hilos en FastAPI
engine = create_engine(
    DB, 
    connect_args={"check_same_thread": False}
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

def get_db():
    """Dependencia para inyectar la sesión de base de datos en los endpoints de FastAPI"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()