import os
import pandas as pd
from datetime import datetime

RUTA_CARPETA = "data/input"
RUTA_SALIDA = "data/processed"
RUTA_ERRORES = "data/errors"


def asegurar_carpetas():
    """Crear carpetas si no existen."""
    os.makedirs(RUTA_CARPETA, exist_ok=True)
    os.makedirs(RUTA_SALIDA, exist_ok=True)
    os.makedirs(RUTA_ERRORES, exist_ok=True)


def procesar_carpeta_local():
    """
    Procesa automáticamente todos los CSV dentro de data/input.
    Limpia, corrige y los mueve a /processed.
    """
    asegurar_carpetas()
    archivos = [f for f in os.listdir(RUTA_CARPETA) if f.endswith(".csv")]

    if not archivos:
        return "Sin archivos nuevos."

    resultados = []

    for archivo in archivos:
        ruta_archivo = os.path.join(RUTA_CARPETA, archivo)

        try:
            df = pd.read_csv(ruta_archivo)

            # LIMPIEZA AUTOMÁTICA
            df = df.drop_duplicates()
            df = df.fillna(0)

            # AGREGAR METADATOS
            df["procesado_el"] = datetime.now()

            # GUARDAR RESULTADO
            nueva_ruta = os.path.join(RUTA_SALIDA, f"procesado_{archivo}")
            df.to_csv(nueva_ruta, index=False)

            resultados.append(f"Procesado OK → {archivo}")

            # BORRAR ORIGINAL
            os.remove(ruta_archivo)

        except Exception as e:
            # SI FALLA → MOVER A CARPETA DE ERRORES
            nueva_ruta = os.path.join(RUTA_ERRORES, f"ERROR_{archivo}")
            os.rename(ruta_archivo, nueva_ruta)
            resultados.append(f"ERROR en {archivo}: {e}")

    return resultados
def procesar_api_externa():
    """
    Procesa datos obtenidos desde una API externa.
    (Función placeholder: puedes implementar la lógica real más adelante)
    """
    print("[AUTO] Procesando datos desde API externa... (placeholder)")
