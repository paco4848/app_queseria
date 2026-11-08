# Importamos la base declarativa fundamental desde session.py
from SCR.Db.Session import Base

# Importamos ABSOLUTAMENTE TODOS los modelos de la aplicación.
# Esto es vital para que SQLAlchemy registre las tablas en el metadata global 
# al momento de ejecutar Base.metadata.create_all(bind=engine).
from SCR.Models.cheese import CheeseVariety, PricePerKg
from SCR.Models.batch import Batch
from SCR.Models.receipt import Receipt, PaymentType
from SCR.Models.users import User