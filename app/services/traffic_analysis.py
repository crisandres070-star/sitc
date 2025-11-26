import pandas as pd

def analizar_trafico(df: pd.DataFrame):
    # Normalizar nombres de columnas
    df.columns = [c.lower() for c in df.columns]

    # Suponemos que hay columnas:
    # "hora", "velocidad", "flujo"
    # Si no existen, se ajusta después

    # Nivel de congestión por velocidad
    df["nivel_congestion"] = df["velocidad"].apply(lambda v: 
        "ALTA" if v < 10 else
        "MEDIA" if v < 25 else
        "BAJA"
    )

    # Horas punta
    horas_punta = (
        df.groupby("hora")["flujo"]
        .mean()
        .sort_values(ascending=False)
        .head(3)
        .index.tolist()
    )

    # Calles más congestionadas
    try:
        calles_criticas = (
            df.groupby("calle")["velocidad"]
            .mean()
            .sort_values()
            .head(5)
            .index.tolist()
        )
    except:
        calles_criticas = ["No disponible"]

    # Resumen general
    resumen = {
        "total_registros": len(df),
        "horas_punta_detectadas": horas_punta,
        "calles_mas_criticas": calles_criticas,
        "congestion_por_registro": df["nivel_congestion"].value_counts().to_dict()
    }

    return resumen
