import os
import secrets
from pathlib import Path
from pydantic_settings import BaseSettings

def get_or_create_secret_key() -> str:
    # 1. Prioridad: variable de entorno o .env
    env_key = os.getenv("SECRET_KEY", "").strip()
    if len(env_key) >= 32:
        return env_key

    # 2. Archivo persistente local (para que desktop.exe funcione en cualquier PC sin fallar)
    # Ajusta BASE_DATA_DIR a la misma carpeta fija donde guardas Quesos.db
    base_dir = Path(os.getenv("CURADOTRACK_DATA_DIR", Path.home() / "CuradoTrack"))
    base_dir.mkdir(parents=True, exist_ok=True)
    key_file = base_dir / ".secret_key"

    if key_file.exists():
        saved_key = key_file.read_text(encoding="utf-8").strip()
        if len(saved_key) >= 32:
            return saved_key

    # 3. Primera ejecución: generar clave criptográfica segura de 64 chars
    new_key = secrets.token_hex(32)
    key_file.write_text(new_key, encoding="utf-8")
    return new_key


class Settings(BaseSettings):
    SECRET_KEY: str = get_or_create_secret_key()
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 480

    class Config:
        env_file = ".env"
        extra = "ignore"


settings = Settings()