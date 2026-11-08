from sqlalchemy.orm import Session
from SCR.Models.batch import Batch
from SCR.Schemas.batch import BatchCreate

class BatchService:
    """
    Clase que agrupa la lógica de negocio para la producción de quesos (lotes).
    """

    @staticmethod
    def create_batch(db: Session, batch_in: BatchCreate) -> Batch:
        """
        Registra un nuevo lote de producción de queso en el sistema.
        """
        # 1. Creamos el objeto Batch con los datos de entrada
        db_batch = Batch(
            variety_id=batch_in.variety_id,
            total_weight_kg=batch_in.total_weight_kg,
            milk_liters_used=batch_in.milk_liters_used,
            quantity_units=batch_in.quantity_units
        )

        # 2. Guardamos en la base de datos
        db.add(db_batch)
        db.commit()
        db.refresh(db_batch)

        return db_batch