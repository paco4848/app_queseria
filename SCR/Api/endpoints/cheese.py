from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

# Ajusta estas rutas de importación según la estructura de carpetas de tu proyecto
from SCR.Db.Session import get_db
from SCR.Models.cheese import CheeseVariety  # Tu modelo SQLAlchemy de Variedad de Queso
from SCR.Schemas.cheese import CheeseVarietyCreate, CheeseVarietyResponse  # Tus esquemas Pydantic
from SCR.Api.depends import get_current_user  # La dependencia de seguridad JWT que creamos

router = APIRouter(
    prefix="/cheeses",
    tags=["Variedades de Queso"],
    responses={404: {"description": "No encontrado"}}
)

@router.get("/varieties/", response_model=List[CheeseVarietyResponse])
def get_varieties(db: Session = Depends(get_db)):
    """Obtiene el listado completo de todas las variedades de queso registradas."""
    varieties = db.query(CheeseVariety).all()
    return varieties

@router.post("/varieties/", response_model=CheeseVarietyResponse, status_code=status.HTTP_201_CREATED)
def create_variety(
    variety_in: CheeseVarietyCreate, 
    db: Session = Depends(get_db),
    current_user: str = Depends(get_current_user)  # Protegido por Token Bearer
):
    """Crea una nueva variedad de queso en el catálogo."""
    # Opcional: Validar si ya existe una variedad con el mismo nombre
    existing = db.query(CheeseVariety).filter(CheeseVariety.name == variety_in.name).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Ya existe una variedad de queso registrada con ese nombre."
        )

    new_variety = CheeseVariety(
        name=variety_in.name,
        description=variety_in.description
    )
    db.add(new_variety)
    db.commit()
    db.refresh(new_variety)
    return new_variety

@router.put("/varieties/{variety_id}", response_model=CheeseVarietyResponse)
def update_variety(
    variety_id: int, 
    variety_in: CheeseVarietyCreate, 
    db: Session = Depends(get_db),
    current_user: str = Depends(get_current_user)  # Protegido por Token Bearer
):
    """Actualiza una variedad de queso existente."""
    variety = db.query(CheeseVariety).filter(CheeseVariety.id == variety_id).first()
    if not variety:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Variedad de queso no encontrada."
        )
    
    variety.name = variety_in.name
    variety.description = variety_in.description
    db.commit()
    db.refresh(variety)
    return variety

@router.delete("/varieties/{variety_id}", status_code=status.HTTP_200_OK)
def delete_variety(
    variety_id: int, 
    db: Session = Depends(get_db),
    current_user: str = Depends(get_current_user)  # Protegido por Token Bearer
):
    """Elimina una variedad de queso por su ID."""
    variety = db.query(CheeseVariety).filter(CheeseVariety.id == variety_id).first()
    if not variety:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Variedad de queso no encontrada."
        )
    
    db.delete(variety)
    db.commit()
    return {"message": "Variedad de queso eliminada con éxito", "id": variety_id}