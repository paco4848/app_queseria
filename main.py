import os
import sys
from datetime import datetime
from typing import List
from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from fastapi.responses import HTMLResponse
from SCR.Db.Session import engine, get_db
from SCR.Db.Base import Base
from SCR.Models.cheese import CheeseVariety
from SCR.Models.batch import Batch
from SCR.Models.receipt import Receipt
from SCR.Models.users import User
from SCR.Schemas.cheese import CheeseVarietyCreate, CheeseVarietyUpdate, CheeseVarietyResponse
from SCR.Schemas.batch import BatchCreate, BatchUpdate, BatchResponse
from SCR.Schemas.receipt import ReceiptCreate, ReceiptUpdate, ReceiptResponse, PagoCreate
from SCR.Core.security import get_current_user, verify_password, create_access_token, get_password_hash

# Crear tablas si no existen
Base.metadata.create_all(bind=engine)

app = FastAPI(title="CuradoTrack API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.post("/token")
def login_for_access_token(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    print(f"\n[LOGIN] Intento de acceso con usuario: '{form_data.username}'")
    
    # 1. Buscar usuario
    user = db.query(User).filter(User.username == form_data.username).first()
    if not user:
        print(f"[LOGIN ERROR] El usuario '{form_data.username}' NO existe en la base de datos.")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Usuario no encontrado en el sistema",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    print(f"[LOGIN] Usuario encontrado (ID: {user.id}, Activo: {user.is_active}). Verificando contraseña...")
    
    # 2. Verificar contraseña
    try:
        password_valid = verify_password(form_data.password, user.hashed_password)
        print(f"[LOGIN] ¿Contraseña válida?: {password_valid}")
    except Exception as e:
        print(f"[LOGIN EXCEPTION] Error crítico al verificar contraseña con passlib/bcrypt: {e}")
        raise e

    if not password_valid or not user.is_active:
        print(f"[LOGIN ERROR] Contraseña incorrecta o usuario inactivo.")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Usuario o contraseña incorrectos",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # 3. Crear token
    print(f"[LOGIN ÉXITO] Credenciales correctas. Generando token para {user.username}...")
    access_token = create_access_token(data={"sub": user.username})
    return {"access_token": access_token, "token_type": "bearer"}

ALLOWED_ORIGINS = [
    "http://127.0.0.1:8000",
    "http://localhost:8000",
    "http://127.0.0.1:8123",
    "http://localhost:8123",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://127.0.0.1:8000",
        "http://localhost:8000",
        "null",
    ],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["*"],
)


# El endpoint de login (/token) sigue público para emitir el token JWT

@app.get("/cheeses/varieties/", response_model=list[CheeseVarietyResponse])
def get_varieties(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return db.query(CheeseVariety).all()

@app.get("/batches/", response_model=list[BatchResponse])
def get_batches(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return db.query(Batch).all()

@app.get("/receipts/", response_model=list[ReceiptResponse])
def get_receipts(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return db.query(Receipt).all()





# --- RUTAS DE VARIEDADES ---
@app.get("/cheeses/varieties/", response_model=List[CheeseVarietyResponse])
def get_varieties(db: Session = Depends(get_db)):
    return db.query(CheeseVariety.Model if hasattr(CheeseVariety, 'Model') else CheeseVariety).all()

@app.post("/cheeses/varieties/", response_model=CheeseVarietyResponse, status_code=status.HTTP_201_CREATED)
def create_variety(variety: CheeseVarietyCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    db_variety = CheeseVariety(
        name=variety.name,
        description=variety.description,
        price_per_kg=variety.price_per_kg
    )
    db.add(db_variety)
    db.commit()
    db.refresh(db_variety)
    return db_variety


@app.post("/cuenta-corriente/pagar")
def registrar_pago_cuenta_corriente(pago: PagoCreate, db: Session = Depends(get_db)):
    if pago.monto <= 0:
        raise HTTPException(status_code=400, detail="El monto a pagar debe ser mayor a cero.")

    # 1. Buscar al cliente (ajusta 'Cliente' y 'saldo_cuenta_corriente' al nombre exacto en tu models.py)
    cliente = db.query(cliente).filter(cliente.id == pago.cliente_id).first()
    if not cliente:
        raise HTTPException(status_code=404, detail="Cliente no encontrado.")

    if pago.monto > cliente.saldo_cuenta_corriente:
        raise HTTPException(
            status_code=400, 
            detail=f"El pago (${pago.monto}) supera la deuda actual (${cliente.saldo_cuenta_corriente})."
        )

    # 2. Descontar el monto de la deuda
    cliente.saldo_cuenta_corriente -= pago.monto

    # 3. (Opcional) Si tienes una tabla de historial de movimientos/pagos, regístralo aquí:
    # nuevo_movimiento = MovimientoCC(
    #     cliente_id=cliente.id,
    #     tipo="PAGO",
    #     monto=pago.monto,
    #     fecha=datetime.now(),
    #     detalle=pago.observacion
    # )
    # db.add(nuevo_movimiento)

    db.commit()
    db.refresh(cliente)

    return {
        "mensaje": "Pago registrado correctamente",
        "cliente": cliente.nombre,
        "nuevo_saldo": cliente.saldo_cuenta_corriente
        }

@app.put("/cheeses/varieties/{variety_id}", response_model=CheeseVarietyResponse)
def update_variety(variety_id: int, variety_in: CheeseVarietyUpdate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    variety = db.query(CheeseVariety).filter(CheeseVariety.id == variety_id).first()
    if not variety:
        raise HTTPException(status_code=404, detail="Variedad no encontrada.")
    if variety_in.name is not None:
        variety.name = variety_in.name
    if variety_in.description is not None:
        variety.description = variety_in.description
    if variety_in.price_per_kg is not None:
        variety.price_per_kg = variety_in.price_per_kg
    db.commit()
    db.refresh(variety)
    return variety
@app.delete("/cheeses/varieties/{variety_id}")
def delete_variety(variety_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    variety = db.query(CheeseVariety).filter(CheeseVariety.id == variety_id).first()
    if not variety:
        raise HTTPException(status_code=404, detail="Variedad no encontrada.")
    db.delete(variety)
    db.commit()
    return {"detail": "Variedad eliminada correctamente."}

# --- RUTAS DE LOTES ---
@app.get("/batches/", response_model=List[BatchResponse])
def get_batches(db: Session = Depends(get_db)):
    return db.query(Batch).all()

@app.post("/batches/", response_model=BatchResponse, status_code=status.HTTP_201_CREATED)
def create_batch(batch: BatchCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    variety = db.query(CheeseVariety).filter(CheeseVariety.id == batch.variety_id).first()
    if not variety:
        raise HTTPException(status_code=400, detail="El variety_id especificado no existe.")
    
    db_batch = Batch(
        variety_id=batch.variety_id,
        total_weight_kg=batch.total_weight_kg,
        milk_liters_used=batch.milk_liters_used,
        quantity_units=batch.quantity_units,
        production_date=batch.production_date or datetime.utcnow()
    )
    db.add(db_batch)
    db.commit()
    db.refresh(db_batch)
    return db_batch

@app.put("/batches/{batch_id}", response_model=BatchResponse)
def update_batch(batch_id: int, batch_in: BatchUpdate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    batch = db.query(Batch).filter(Batch.id == batch_id).first()
    if not batch:
        raise HTTPException(status_code=404, detail="Lote no encontrado.")
    
    if batch_in.variety_id is not None:
        variety = db.query(CheeseVariety).filter(CheeseVariety.id == batch_in.variety_id).first()
        if not variety:
            raise HTTPException(status_code=400, detail="El variety_id especificado no existe.")
        batch.variety_id = batch_in.variety_id
    if batch_in.total_weight_kg is not None:
        if batch_in.total_weight_kg < 0:
            raise HTTPException(status_code=400, detail="El peso no puede ser negativo.")
        batch.total_weight_kg = batch_in.total_weight_kg
    if batch_in.milk_liters_used is not None:
        batch.milk_liters_used = batch_in.milk_liters_used
    if batch_in.quantity_units is not None:
        batch.quantity_units = batch_in.quantity_units
    if batch_in.production_date is not None:
        batch.production_date = batch_in.production_date

    db.commit()
    db.refresh(batch)
    return batch

@app.delete("/batches/{batch_id}")
def delete_batch(batch_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    batch = db.query(Batch).filter(Batch.id == batch_id).first()
    if not batch:
        raise HTTPException(status_code=404, detail="Lote no encontrado.")
    db.delete(batch)
    db.commit()
    return {"detail": "Lote eliminado correctamente."}

# --- RUTAS DE RECIBOS ---
@app.get("/receipts/", response_model=List[ReceiptResponse])
def get_receipts(db: Session = Depends(get_db)):
    return db.query(Receipt).all()

@app.post("/receipts/", response_model=ReceiptResponse, status_code=status.HTTP_201_CREATED)
def create_receipt(receipt: ReceiptCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    expected_total = receipt.quantity_sold * receipt.unit_price
    if abs(expected_total - receipt.total_price) > 1.0: # Margen de tolerancia mínima por redondeo
        raise HTTPException(status_code=400, detail="El importe total no coincide con la cantidad multiplicada por el precio unitario.")

    db_receipt = Receipt(**receipt.dict())
    db.add(db_receipt)
    db.commit()
    db.refresh(db_receipt)
    return db_receipt

@app.put("/receipts/{receipt_id}", response_model=ReceiptResponse)
def update_receipt(receipt_id: int, receipt_in: ReceiptUpdate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    receipt = db.query(Receipt).filter(Receipt.id == receipt_id).first()
    if not receipt:
        raise HTTPException(status_code=404, detail="Recibo no encontrado.")
    
    update_data = receipt_in.dict(exclude_unset=True)
    for key, value in update_data.items():
        setattr(receipt, key, value)
    
    db.commit()
    db.refresh(receipt)
    return receipt

@app.delete("/receipts/{receipt_id}")
def delete_receipt(receipt_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    receipt = db.query(Receipt).filter(Receipt.id == receipt_id).first()
    if not receipt:
        raise HTTPException(status_code=404, detail="Recibo no encontrado.")
    db.delete(receipt)
    db.commit()
    return {"detail": "Recibo eliminado correctamente."}


@app.get("/", response_class=HTMLResponse)
def serve_frontend():
    # Detectar si está corriendo dentro del .exe de PyInstaller o en desarrollo
    if hasattr(sys, '_MEIPASS'):
        base_path = sys._MEIPASS
    else:
        base_path = os.path.dirname(os.path.abspath(__file__))
    
    # Ruta donde se encuentra index.html
    html_path = os.path.join(base_path, "index.html")
    
    if os.path.exists(html_path):
        with open(html_path, "r", encoding="utf-8") as f:
            return f.read()
    return "<h1>Error: No se encontró el archivo index.html</h1>"
