from sqlalchemy.orm import Session
from SCR.Models.receipt import Receipt
from SCR.Schemas.receipt import ReceiptCreate

class ReceiptService:
    """
    Clase que agrupa la lógica de negocio relacionada con las ventas y recibos.
    """
    
    @staticmethod
    def create_receipt(db: Session, receipt_in: ReceiptCreate) -> Receipt:
        """
        Registra un nuevo recibo de venta en la base de datos.
        Aquí podemos aplicar reglas de negocio adicionales (ej: verificar totales, 
        auditar qué secretaria lo emitió, etc.).
        """
        # 1. Instanciamos el modelo de SQLAlchemy con los datos validados por Pydantic
        db_receipt = Receipt(
            client_name=receipt_in.client_name,
            sold_material=receipt_in.sold_material,
            unit_price=receipt_in.unit_price,
            quantity_sold=receipt_in.quantity_sold,
            total_price=receipt_in.total_price,
            payment_type=receipt_in.payment_type,
            cheque_number=receipt_in.cheque_number,
            cheque_issue_date=receipt_in.cheque_issue_date,
            cheque_payment_date=receipt_in.cheque_payment_date,
            cheque_bank=receipt_in.cheque_bank
        )

        # 2. Añadimos el recibo a la sesión activa de la base de datos
        db.add(db_receipt)
        
        # 3. Confirmamos la transacción (Commit)
        db.commit()
        
        # 4. Refrescamos el objeto para obtener el ID generado automáticamente y las fechas por defecto
        db.refresh(db_receipt)
        
        return db_receipt