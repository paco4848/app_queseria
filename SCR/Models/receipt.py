from datetime import datetime
from sqlalchemy import Column, Integer, String, Float, DateTime, Enum as SQLEnum, CheckConstraint
import enum
from SCR.Db.Session import Base

class PaymentType(str, enum.Enum):
    """Enumerador estricto para los métodos de pago permitidos en el negocio."""
    TRANSFERENCIA = "transferencia"
    EFECTIVO = "efectivo"
    CHEQUE = "cheque"
    CUENTA_CORRIENTE = "cuenta corriente"


class Receipt(Base):
    """
    Modelo de Recibo de Venta: Registra la transacción comercial, 
    el material vendido y el método de pago seleccionado.
    """
    __tablename__ = "receipts"

    id = Column(Integer, primary_key=True, index=True)
    client_name = Column(String(100), index=True, nullable=False)  # Nombre del cliente (indexado para búsquedas rápidas)
    sold_material = Column(String(100), nullable=False)           # Material vendido (ej. "Horma de Sardo", "5kg de Cremoso")
    unit_price = Column(Float, nullable=False)                    # Precio por unidad o por kilo
    quantity_sold = Column(Float, nullable=False)                 # Cantidad vendida (unidades o kg)
    total_price = Column(Float, nullable=False)                   # Precio total de la venta
    issued_at = Column(DateTime, default=datetime.utcnow, nullable=False) # Fecha de emisión del recibo

    # Método de pago obligatorio basado en el Enum
    payment_type = Column(SQLEnum(PaymentType), nullable=False)

    # --- DATOS ESPECÍFICOS DE CHEQUE (Opcionales por diseño de base de datos) ---
    # Solo se completan si payment_type es 'cheque'
    cheque_number = Column(String(50), nullable=True)     # Número de identificación del cheque
    cheque_issue_date = Column(DateTime, nullable=True)   # Fecha en que se emitió/elaboró el cheque
    cheque_payment_date = Column(DateTime, nullable=True) # Fecha estipulada para el cobro
    cheque_bank = Column(String(100), nullable=True)        # Banco emisor (opcional)

    # Restricciones para asegurar montos y cantidades válidas en las ventas
    __table_args__ = (
        CheckConstraint('total_price > 0', name='check_total_price_positive'),
        CheckConstraint('quantity_sold > 0', name='check_quantity_sold_positive'),
    )