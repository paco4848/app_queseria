from datetime import datetime, timedelta
from SCR.Db.Session import SessionLocal
from SCR.Models.cheese import CheeseVariety, PricePerKg
from SCR.Models.batch import Batch
from SCR.Models.receipt import Receipt, PaymentType
from SCR.Models.users import User
from SCR.Core.security import get_password_hash

def run_seed():
    db = SessionLocal()
    print("🌱 Iniciando la carga de datos de prueba (Seed)...")

    try:
        # 1. Crear Variedades y Precios por Kilo
        varieties_data = [
            {"name": "Sardo", "desc": "Queso duro de estacionamiento", "price": 5500.0},
            {"name": "Mozzarella", "desc": "Queso blando para fundir", "price": 4800.0},
            {"name": "Tybo", "desc": "Queso semiduro en barra", "price": 5200.0},
            {"name": "Cremoso", "desc": "Queso fresco y blando", "price": 4200.0},
        ]

        variety_objs = {}
        for item in varieties_data:
            variety = db.query(CheeseVariety).filter(CheeseVariety.name == item["name"]).first()
            if not variety:
                variety = CheeseVariety(name=item["name"], description=item["desc"])
                db.add(variety)
                db.commit()
                db.refresh(variety)
                print(f"✅ Variedad creada: {variety.name}")
            
            variety_objs[item["name"]] = variety

            # Crear o actualizar el precio vigente
            price_record = db.query(PricePerKg).filter(PricePerKg.variety_id == variety.id).first()
            if not price_record:
                price_record = PricePerKg(variety_id=variety.id, price=item["price"])
                db.add(price_record)
                db.commit()
                print(f"   💰 Precio asignado a {variety.name}: ${item['price']}")

        # 2. Crear Personal Administrativo (Secretarias)
        users_data = [
            {"username": "María Gómez", "password": "password123"},
            {"username": "Ana Pérez", "password": "securepassword456"}
        ]
        for u in users_data:
            existing_user = db.query(User).filter(User.username == u["username"]).first()
            if not existing_user:
                hashed_pwd = get_password_hash(u["password"])
                user = User(username=u["username"], hashed_password=hashed_pwd, is_active=True)
                db.add(user)
                db.commit()
                print(f"👤 Secretaria registrada: {u['username']}")

        # 3. Crear Lotes de Producción en Cava
        if "Sardo" in variety_objs:
            sardo_batch = Batch(
                variety_id=variety_objs["Sardo"].id,
                total_weight_kg=150.0,
                milk_liters_used=1200.0,
                quantity_units=35
            )
            db.add(sardo_batch)
            print("🧀 Lote de Sardo creado en cava.")

        if "Cremoso" in variety_objs:
            cremoso_batch = Batch(
                variety_id=variety_objs["Cremoso"].id,
                total_weight_kg=200.0,
                milk_liters_used=1500.0,
                quantity_units=50
            )
            db.add(cremoso_batch)
            print("🧀 Lote de Cremoso creado en cava.")
        
        db.commit()

        # 4. Crear Recibos de Venta (Probando Transferencia y Cheque obligatorio)
        receipt1 = Receipt(
            client_name="Supermercado El Gaucho",
            sold_material="40 kg de Sardo",
            unit_price=5500.0,
            quantity_sold=40.0,
            total_price=220000.0,
            payment_type=PaymentType.TRANSFERENCIA
        )
        db.add(receipt1)

        receipt2 = Receipt(
            client_name="Distribuidora Lácteos del Sur",
            sold_material="100 kg de Tybo",
            unit_price=5200.0,
            quantity_sold=100.0,
            total_price=520000.0,
            payment_type=PaymentType.CHEQUE,
            cheque_number="CH-98765432",
            cheque_issue_date=datetime.utcnow(),
            cheque_payment_date=datetime.utcnow() + timedelta(days=30),
            cheque_bank="Banco Macro"
        )
        db.add(receipt2)
        db.commit()

        print("📄 Recibos comerciales creados con éxito (incluyendo pago por cheque).")
        print("\n🚀 ¡Base de datos poblada por completo con datos de prueba!")

    except Exception as e:
        db.rollback()
        print(f"❌ Error al poblar la base de datos: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    run_seed()