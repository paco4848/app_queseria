from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

# Ajusta las rutas de importación según tu estructura de carpetas
from SCR.Db.Session import get_db
from SCR.Models.receipt import Receipt  # Modelo SQLAlchemy para Recibos
from SCR.Schemas.receipt import ReceiptCreate, ReceiptResponse  # Esquemas Pydantic
from SCR.Api.depends import get_current_user  # Dependencia de autenticación JWT

router = APIRouter(
    prefix="/receipts",
    tags=["Recibos y Ventas"],
    responses={404: {"description": "No encontrado"}}
)

@router.get("/", response_model=List[ReceiptResponse])
def get_receipts(db: Session = Depends(get_db)):
    """Obtiene el historial completo de todos los recibos y ventas registradas."""
    receipts = db.query(Receipt).all()
    return receipts

@router.post("/", response_model=ReceiptResponse, status_code=status.HTTP_201_CREATED)
def create_receipt(
    receipt_in: ReceiptCreate, 
    db: Session = Depends(get_db),
    current_user: str = Depends(get_current_user)  # Ruta protegida con JWT
):
    """
    Crea un nuevo recibo o venta comercial.
    Normaliza el tipo de pago a minúsculas y exige validación estricta si es cheque.
    """
    # Normalización del tipo de pago a minúsculas para consistencia en la BD
    payment_type_clean = receipt_in.payment_type.strip().lower()

    # Validar tipos de pago permitidos
    allowed_payment_types = ["efectivo", "transferencia", "cheque", "cuenta corriente"]
    if payment_type_clean not in allowed_payment_types:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Tipo de pago inválido. Debe ser uno de: {', '.join(allowed_payment_types)}"
        )

    # Validar datos obligatorios cuando el tipo de pago es "cheque"
    if payment_type_clean == "cheque":
        if not receipt_in.cheque_number or not receipt_in.cheque_bank:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Para pagos con cheque, el número de cheque y el banco emisor son obligatorios."
            )

    new_receipt = Receipt(
        client_name=receipt_in.client_name,
        sold_material=receipt_in.sold_material,
        payment_type=payment_type_clean,
        quantity_sold=receipt_in.quantity_sold,
        unit_price=receipt_in.unit_price,
        total_price=receipt_in.total_price,
        cheque_number=receipt_in.cheque_number if payment_type_clean == "cheque" else None,
        cheque_bank=receipt_in.cheque_bank if payment_type_clean == "cheque" else None,
        cheque_issue_date=receipt_in.cheque_issue_date if payment_type_clean == "cheque" else None,
        cheque_payment_date=receipt_in.cheque_payment_date if payment_type_clean == "cheque" else None
    )

    db.add(new_receipt)
    db.commit()
    db.refresh(new_receipt)
    return new_receipt

@router.put("/{receipt_id}", response_model=ReceiptResponse)
def update_receipt(
    receipt_id: int, 
    receipt_in: ReceiptCreate, 
    db: Session = Depends(get_db),
    current_user: str = Depends(get_current_user)  # Ruta protegida con JWT
):
    """Actualiza la información de un recibo o venta existente."""
    receipt = db.query(Receipt).filter(Receipt.id == receipt_id).first()
    if not receipt:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Recibo no encontrado."
        )

    payment_type_clean = receipt_in.payment_type.strip().lower()

    if payment_type_clean == "cheque" and (not receipt_in.cheque_number or not receipt_in.cheque_bank):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Para pagos con cheque, el número de cheque y el banco emisor son obligatorios."
        )

    receipt.client_name = receipt_in.client_name
    receipt.sold_material = receipt_in.sold_material
    receipt.payment_type = payment_type_clean
    receipt.quantity_sold = receipt_in.quantity_sold
    receipt.unit_price = receipt_in.unit_price
    receipt.total_price = receipt_in.total_price
    receipt.cheque_number = receipt_in.cheque_number if payment_type_clean == "cheque" else None
    receipt.cheque_bank = receipt_in.cheque_bank if payment_type_clean == "cheque" else None
    receipt.cheque_issue_date = receipt_in.cheque_issue_date if payment_type_clean == "cheque" else None
    receipt.cheque_payment_date = receipt_in.cheque_payment_date if payment_type_clean == "cheque" else None

    db.commit()
    db.refresh(receipt)
    return receipt

@router.delete("/{receipt_id}", status_code=status.HTTP_200_OK)
def delete_receipt(
    receipt_id: int, 
    db: Session = Depends(get_db),
    current_user: str = Depends(get_current_user)  # Ruta protegida con JWT
):
    """Elimina un recibo comercial por su ID."""
    receipt = db.query(Receipt).filter(Receipt.id == receipt_id).first()
    if not receipt:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Recibo no encontrado."
        )
    
    db.delete(receipt)
    db.commit()
    return {"message": "Recibo eliminado con éxito", "id": receipt_id}