from fastapi import FastAPI

from app.routers import data, analysis
from app.core.scheduler import iniciar_scheduler, detener_scheduler

app = FastAPI(
    title="SITC - Sistema Inteligente de Tránsito Comunal",
    version="1.0",
)


@app.on_event("startup")
def startup_event():
    # Iniciar tareas automáticas
    iniciar_scheduler()


@app.on_event("shutdown")
def shutdown_event():
    # Detener tareas automáticas
    detener_scheduler()


app.include_router(data.router)
app.include_router(analysis.router)


@app.get("/")
def home():
    return {"message": "SITC Backend funcionando correctamente"}
