import os
from datetime import datetime, timedelta
from dotenv import load_dotenv
from passlib.context import CryptContext
from jose import jwt
from SCR.Core.config import settings  # Importa tu configuración desde config.py

load_dotenv()

# Contraseña maestra desde el archivo .env
MASTER_PASSWORD = os.getenv("MASTER_PASSWORD", "MiClaveMaestra2026")

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verifica la contraseña normal o la maestra."""
    if plain_password == MASTER_PASSWORD:
        return True
    try:
        truncated_password = plain_password.encode('utf-8')[:72]
        return pwd_context.verify(truncated_password, hashed_password)
    except Exception:
        return False

def get_password_hash(password: str):
    """Genera el hash seguro de una contraseña."""
    truncated_password = password.encode('utf-8')[:72]
    return pwd_context.hash(truncated_password)

def create_access_token(data: dict, expires_delta: timedelta | None = None):
    """
    Crea y firma un token JWT utilizando los datos del usuario (sub) 
    y la configuración del archivo config.py (SECRET_KEY y ALGORITHM).
    """
    to_encode = data.copy()
    
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
        
    to_encode.update({"exp": expire})
    
    # Firma el token usando la clave secreta y el algoritmo definidos en config.py
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    return encoded_jwt