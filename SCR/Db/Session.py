import os
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

# Crear una carpeta persistente en AppData del usuario (ej: C:\Users\TuUsuario\AppData\Roaming\CuradoTrack)
app_data_dir = os.path.join(os.getenv('APPDATA', os.path.expanduser("~")), "CuradoTrack")
os.makedirs(app_data_dir, exist_ok=True)

# Ruta fija y permanente para la base de datos
db_path = os.path.join(app_data_dir, "Quesos.db")
SQLALCHEMY_DATABASE_URL = f"sqlite:///{db_path}"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()