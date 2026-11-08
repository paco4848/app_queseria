from datetime import datetime
from pydantic import BaseModel, Field, model_validator
from SCR.Models.receipt import PaymentType

class ReceiptCreate(BaseModel):
    client_name: str = Field(..., example="Supermercado El Gaucho", description="Nombre del cliente")
    sold_material: str = Field(..., example="5 hormas de Sardo", description="Descripción del material vendido")
    unit_price: float = Field(..., gt=0, example=5000.0, description="Precio unitario o por kilo")
    quantity_sold: float = Field(..., gt=0, example=20.0, description="Cantidad vendida")
    total_price: float = Field(..., gt=0, example=100000.0, description="Precio total de la transacción")
    
    # Método de pago obligatorio
    payment_type: PaymentType = Field(..., example=PaymentType.CHEQUE)

    # Datos específicos del cheque (inicialmente opcionales en el esquema base)
    cheque_number: str | None = Field(None, example="CH-99882233")
    cheque_issue_date: datetime | None = Field(None, example="2026-06-01T00:00:00")
    cheque_payment_date: datetime | None = Field(None, example="2026-07-01T00:00:00")
    cheque_bank: str | None = Field(None, example="Banco Macro", description="Banco emisor (opcional)")

    @model_validator(mode='after')
    def validate_cheque_fields(cls, values):
        """
        VALIDACIÓN CONDICIONAL ESTRICTA:
        Si el método de pago elegido es 'cheque', obliga a que los campos 
        esenciales del cheque estén presentes. Si falta alguno, la API rechaza la petición.
        """
        payment_type = values.payment_type
        
        if payment_type == PaymentType.CHEQUE:
            missing_fields = []
            if not values.cheque_number:
                missing_fields.append("cheque_number")
            if not values.cheque_issue_date:
                missing_fields.append("cheque_issue_date")
            if not values.cheque_payment_date:
                missing_fields.append("cheque_payment_date")
            
            if missing_fields:
                raise ValueError(
                    f"Los siguientes campos son obligatorios cuando el método de pago es 'cheque': {', '.join(missing_fields)}"
                )
        return values


class ReceiptResponse(ReceiptCreate):
    id: int
    issued_at: datetime

    class Config:
        from_attributes = True