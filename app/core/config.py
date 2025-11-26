from pathlib import Path

# Carpeta base del proyecto (SITC/)
BASE_DIR = Path(__file__).resolve().parents[2]

DATA_DIR = BASE_DIR / "data"
INCOMING_DIR = DATA_DIR / "incoming"
PROCESSED_DIR = DATA_DIR / "processed"

# URL de la API externa (puedes cambiarla después)
# Debe devolver un dict tipo: {"hora":[...], "velocidad":[...], ...}
API_EXTERNA_URL = ""  # por ahora vacía, se puede llenar luego

# Asegurarse de que existan las carpetas
for d in (DATA_DIR, INCOMING_DIR, PROCESSED_DIR):
    d.mkdir(parents=True, exist_ok=True)
