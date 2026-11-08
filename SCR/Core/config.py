from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    """
    Clase que centraliza todas las variables de configuración del sistema.
    Busca los valores por defecto o los sobreescribe si existe un archivo .env en la raíz.
    """
    PROJECT_NAME: str = "Queseria"
    VERSION: str = "1.0.0"
    DATABASE_URL: str = "sqlite:///./Queseria.db"
    
    # Llave secreta para firmar tokens de autenticación (JWT)
    SECRET_KEY: str = "Queso1"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30

    MASTER_PASSWORD: str = "MiClaveMaestra2026"
    # En Pydantic v2 se usa model_config en lugar de class Config
    model_config = {"env_file": ".env"}

# Instancia global de configuración para importar en cualquier parte de la app
settings = Settings()