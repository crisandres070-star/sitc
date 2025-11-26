from fastapi import APIRouter, UploadFile, File
import pandas as pd

router = APIRouter(prefix="/data", tags=["Data"])

@router.post("/upload")
async def upload_data(file: UploadFile = File(...)):
    # Leer CSV
    df = pd.read_csv(file.file)

    # Solo para probar: devolver columnas
    return {
        "filename": file.filename,
        "columns": df.columns.tolist(),
        "rows": len(df)
    }
