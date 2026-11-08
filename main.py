from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

# Configuración de base de datos y creación de tablas
from SCR.Db.Session import engine, Base
# Importar todos los modelos SQLAlchemy para asegurar que las tablas se creen
from SCR.Models import users, cheese, batch, receipt

# Importación de Routers Modulares
from SCR.Api.auth import router as auth_router
from SCR.Api.endpoints.cheese import router as cheeses_router
from SCR.Api.endpoints.batch import router as batches_router
from SCR.Api.endpoints.receipt import router as receipts_router

# Crear las tablas en SQLite si aún no existen
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="CuradoTrack API",
    description="Sistema de Auditoría, Control de Inventario y Ventas para Quesería",
    version="1.0.0"
)

# --------------------------------------------------------------------------
# CONFIGURACIÓN DE CORS
# Permite que el frontend (index.html) interactúe con la API sin bloqueos
# --------------------------------------------------------------------------
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # En producción puedes reemplazar con dominios específicos
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --------------------------------------------------------------------------
# INCLUSIÓN DE ROUTERS
# --------------------------------------------------------------------------
app.include_router(auth_router)
app.include_router(cheeses_router)
app.include_router(batches_router)
app.include_router(receipts_router)

# --------------------------------------------------------------------------
# ENDPOINT RAIZ (Health Check)
# --------------------------------------------------------------------------
@app.get("/", tags=["Health Check"])
def root():
    return {
        "status": "online",
        "app": "CuradoTrack Backend API",
        "version": "1.0.0"
    }