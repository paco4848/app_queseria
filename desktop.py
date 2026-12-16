import os
import threading
import uvicorn
import webview
from main import app
from seed import run_seed
from SCR.Db.Session import db_path

def start_server():
    uvicorn.run(app, host="127.0.0.1", port=8000, log_level="warning")

if __name__ == "__main__":
    # Comprobar si la base de datos ya existe en la PC
    db_exists = os.path.exists(db_path)

    # Si es la primera vez que se abre la app, ejecutamos el seed para crear las usuarias y bases
    if not db_exists:
        print(" Primera ejecución: Creando base de datos inicial con usuarias y variedades...")
        run_seed()
    else:
        print(" Base de datos detectada. Abriendo con los datos guardados...")

    # Iniciar FastAPI en segundo plano
    t = threading.Thread(target=start_server, daemon=True)
    t.start()

    # Abrir la ventana de escritorio
    webview.create_window(
        "CuradoTrack | Gestión de Quesería",
        "http://127.0.0.1:8000",
        width=1280,
        height=800,
        min_size=(800, 600)
    )
    webview.start()