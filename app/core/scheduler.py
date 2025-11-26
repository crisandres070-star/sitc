from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.interval import IntervalTrigger

# Import correct functions from auto_processor
from app.services.auto_processor import procesar_carpeta_local, procesar_api_externa

scheduler = BackgroundScheduler()


def iniciar_scheduler():
    """Inicia las tareas automáticas del sistema SITC."""

    # Cada 2 minutos: revisar carpeta local
    scheduler.add_job(
        procesar_carpeta_local,
        IntervalTrigger(minutes=2),
        id="carpeta_local",
        replace_existing=True,
    )

    # Cada 5 minutos: revisar API externa
    scheduler.add_job(
        procesar_api_externa,
        IntervalTrigger(minutes=5),
        id="api_externa",
        replace_existing=True,
    )

    scheduler.start()
    print("[AUTO] Scheduler iniciado (carpeta local + API externa).")


def detener_scheduler():
    """Detiene el scheduler de tareas automáticas."""
    scheduler.shutdown()
    print("[AUTO] Scheduler detenido.")
