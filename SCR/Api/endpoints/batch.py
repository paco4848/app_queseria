from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

# Ajusta estas importaciones según la estructura de carpetas de tu proyecto
from SCR.Db.Session import get_db
from SCR.Models.batch import Batch  # Tu modelo SQLAlchemy de Lote
from SCR.Schemas.batch import BatchCreate, BatchResponse, BatchUpdate  # Tus esquemas Pydantic
from SCR.Api.depends import get_current_user  # La dependencia de seguridad JWT

router = APIRouter(
    prefix="/batches",
    tags=["Lotes de Producción"],
    responses={404: {"description": "No encontrado"}}
)

@router.get("/", response_model=List[BatchResponse])
def get_batches(db: Session = Depends(get_db)):
    """Obtiene el listado completo de todos los lotes de queso registrados en cava."""
    batches = db.query(Batch).all()
    return batches

@router.post("/", response_model=BatchResponse, status_code=status.HTTP_201_CREATED)
def create_batch(
    batch_in: BatchCreate, 
    db: Session = Depends(get_db),
    current_user: str = Depends(get_current_user)  # Protegido por Token Bearer
):
    """Crea un nuevo lote de producción de queso."""
    new_batch = Batch(
        variety_id=batch_in.variety_id,
        total_weight_kg=batch_in.total_weight_kg,
        milk_liters_used=batch_in.milk_liters_used,
        quantity_units=batch_in.quantity_units
    )
    db.add(new_batch)
    db.commit()
    db.refresh(new_batch)
    return new_batch

@router.put("/{batch_id}", response_model=BatchResponse)
def update_batch(
    batch_id: int, 
    batch_in: BatchUpdate, 
    db: Session = Depends(get_db),
    current_user: str = Depends(get_current_user)  # Protegido por Token Bearer
):
    """Actualiza la información de un lote existente de forma parcial o total."""
    batch = db.query(Batch).filter(Batch.id == batch_id).first()
    if not batch:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Lote de producción no encontrado."
        )
    
    # Actualizamos únicamente los campos que no vengan vacíos/nulos
    if batch_in.variety_id is not None:
        batch.variety_id = batch_in.variety_id
    if batch_in.total_weight_kg is not None:
        batch.total_weight_kg = batch_in.total_weight_kg
    if batch_in.milk_liters_used is not None:
        batch.milk_liters_used = batch_in.milk_liters_used
    if batch_in.quantity_units is not None:
        batch.quantity_units = batch_in.quantity_units
    
    db.commit()
    db.refresh(batch)
    return batch

@router.delete("/{batch_id}", status_code=status.HTTP_200_OK)
def delete_batch(
    batch_id: int, 
    db: Session = Depends(get_db),
    current_user: str = Depends(get_current_user)  # Protegido por Token Bearer
):
    """Elimina un lote de producción por su ID."""
    batch = db.query(Batch).filter(Batch.id == batch_id).first()
    if not batch:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Lote de producción no encontrado."
        )
    
    db.delete(batch)
    db.commit()
    return {"message": "Lote eliminado con éxito", "id": batch_id}