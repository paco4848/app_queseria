import os
import getpass
from SCR.Db.Session import SessionLocal, engine
from SCR.Db.Base import Base
from SCR.Models.users import User
from SCR.Models.cheese import CheeseVariety
from SCR.Models.batch import Batch
from SCR.Core.security import get_password_hash
from datetime import datetime

def get_initial_password(username: str) -> str:
    env_pwd = os.getenv("SEED_DEFAULT_PASSWORD", "").strip()
    if env_pwd:
        if len(env_pwd) < 8:
            raise ValueError("SEED_DEFAULT_PASSWORD debe tener al menos 8 caracteres.")
        return env_pwd

    while True:
        pwd = getpass.getpass(f"Define contraseña inicial para {username} (mín. 8 caracteres): ").strip()
        if len(pwd) < 8:
            print("La contraseña debe tener al menos 8 caracteres.")
            continue
        confirm = getpass.getpass("Confirma la contraseña: ").strip()
        if pwd != confirm:
            print("Las contraseñas no coinciden. Intenta de nuevo.")
            continue
        return pwd

def run_seed():
    # Asegurar que las tablas existan con la nueva estructura
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()

    print("🌱 Iniciando carga de datos (Seed con actualizaciones)...")

    # 1. Crear Usuarios con la misma contraseña y los nombres solicitados
    users_data = [
        {"username": "verogastaldi", "name": "Vero Gastaldi"},
        {"username": "lorenaamaya", "name": "Lorena Amaya"},
]

    for u in users_data:
        raw_username = u["username"].strip()
        existing = db.query(User).filter(User.username == raw_username).first()
        raw_password = get_initial_password(raw_username)

        if existing:
            existing.hashed_password = get_password_hash(raw_password)
            existing.is_active = True
        else:
            new_user = User(
                username=raw_username,
                hashed_password=get_password_hash(raw_password),
                is_active=True,
            )
        db.add(new_user)
    # 2. Crear Variedades de Queso Iniciales con su respectivo precio por kilo
    varieties_data = [
        {"name": "Pategrás", "description": "Queso semiduro, graso, de pasta compacta.", "price_per_kg": 8500.0},
        {"name": "Reggianito", "description": "Queso de pasta dura, ideal para rallar.", "price_per_kg": 11000.0},
        {"name": "Tybo", "description": "Queso blando y cremoso, excelente para sándwiches.", "price_per_kg": 7200.0},
        {"name": "Sardo", "description": "Queso de pasta dura y quebradiza.", "price_per_kg": 9000.0},
        {"name": "Masa Mozzarella", "description": "Masa para hilado y producción.", "price_per_kg": 6000.0}
    ]

    created_varieties = []
    for v_data in varieties_data:
        existing = db.query(CheeseVariety).filter(CheeseVariety.name == v_data["name"]).first()
        if not existing:
            new_var = CheeseVariety(
                name=v_data["name"],
                description=v_data["description"],
                price_per_kg=v_data["price_per_kg"]
            )
            db.add(new_var)
            db.commit()
            db.refresh(new_var)
            created_varieties.append(new_var)
            print(f"🧀 Variedad creada: {new_var.name} ($ {new_var.price_per_kg}/kg)")
        else:
            # Actualizar precio por si ya existía
            existing.price_per_kg = v_data["price_per_kg"]
            db.commit()
            created_varieties.append(existing)

    # 3. Crear Lotes de Prueba iniciales en Cava
    if created_varieties:
        existing_batch = db.query(Batch).first()
        if not existing_batch:
            sample_batches = [
                Batch(
                    variety_id=created_varieties[0].id,
                    total_weight_kg=150.0,
                    milk_liters_used=1200.0,
                    quantity_units=30,
                    production_date=datetime.utcnow()
                ),
                Batch(
                    variety_id=created_varieties[1].id,
                    total_weight_kg=975.0,
                    milk_liters_used=8000.0,
                    quantity_units=150,
                    production_date=datetime.utcnow()
                ),
                Batch(
                    variety_id=created_varieties[2].id,
                    total_weight_kg=5938.0,
                    milk_liters_used=45000.0,
                    quantity_units=600,
                    production_date=datetime.utcnow()
                )
            ]
            db.add_all(sample_batches)
            print("📦 Lotes iniciales de prueba creados en cava.")

    db.commit()
    db.close()
    print("🚀 ¡Seed ejecutado y actualizado con éxito!")

if __name__ == "__main__":
    run_seed()