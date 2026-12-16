from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field

class ReceiptCreate(BaseModel):
    client_name: str
    sold_material: str
    payment_type: str
    quantity_sold: float = Field(..., gt=0)
    unit_price: float = Field(..., gt=0, description="El precio unitario debe ser mayor a 0")
    total_price: float = Field(..., gt=0)
    cheque_number: Optional[str] = None
    cheque_bank: Optional[str] = None
    cheque_issue_date: Optional[datetime] = None
    cheque_payment_date: Optional[datetime] = None

class ReceiptUpdate(BaseModel):
    client_name: Optional[str] = None
    sold_material: Optional[str] = None
    payment_type: Optional[str] = None
    quantity_sold: Optional[float] = Field(None, gt=0)
    unit_price: Optional[float] = Field(None, gt=0)
    total_price: Optional[float] = Field(None, gt=0)
    cheque_number: Optional[str] = None
    cheque_bank: Optional[str] = None
    cheque_issue_date: Optional[datetime] = None
    cheque_payment_date: Optional[datetime] = None

class ReceiptResponse(BaseModel):
    id: int
    client_name: str
    sold_material: str
    payment_type: str
    quantity_sold: float
    unit_price: float
    total_price: float
    cheque_number: Optional[str] = None
    cheque_bank: Optional[str] = None
    cheque_issue_date: Optional[datetime] = None
    cheque_payment_date: Optional[datetime] = None

    class Config:
        from_attributes = True

class PagoCreate(BaseModel):
    cliente_id: int
    monto: float
    observacion: str = "Pago a cuenta corriente"