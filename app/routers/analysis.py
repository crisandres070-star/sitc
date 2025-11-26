from fastapi import APIRouter
import pandas as pd
from pathlib import Path
import json

from app.services.traffic_analysis import analizar_trafico
from app.core.config import PROCESSED_DIR

router = APIRouter(prefix="/analysis", tags=["Analysis"])


@router.post("/trafico")
async def analizar(data: dict):
    df = pd.DataFrame(data)
    resultado = analizar_trafico(df)
    return resultado


@router.get("/ultimo")
async def obtener_ultimo_resultado():
    """Devuelve el último análisis generado de forma automática."""
    ruta = PROCESSED_DIR / "ultimo_resultado.json"
    if not ruta.exists():
        return {"detail": "Aún no hay análisis automáticos generados."}

    with open(ruta, encoding="utf-8") as f:
        data = json.load(f)

    return data
