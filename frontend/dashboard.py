import streamlit as st
import pandas as pd
import requests
import plotly.express as px

# -----------------------------------------------------
# CONFIGURACIÓN GENERAL
# -----------------------------------------------------
st.set_page_config(
    page_title="SITC - Sistema Inteligente de Tránsito Comunal",
    layout="wide"
)

# Barra lateral (información)
st.sidebar.title("🧠 SITC")
st.sidebar.markdown(
    """
    **Sistema Inteligente de Tránsito Comunal**

    Este panel muestra un análisis automático del flujo vehicular
    a partir de datos históricos o levantados por la municipalidad.

    1. Sube un archivo CSV  
    2. El motor de IA analiza el tránsito  
    3. Se actualizan KPIs, gráficos y mapa
    """
)

st.sidebar.info("Versión demo local — Prototipo de análisis para municipalidades.")

# -----------------------------------------------------
# CARGAR ÚLTIMO RESULTADO AUTOMÁTICO SIN SUBIR ARCHIVO
# -----------------------------------------------------
st.markdown("### 🔄 Último análisis automático generado por SITC")

try:
    auto_response = requests.get("http://127.0.0.1:8000/analysis/ultimo")
    if auto_response.status_code == 200:
        auto_data = auto_response.json()

        if "detail" not in auto_data:
            st.success("✔ Último análisis automático cargado correctamente")

            st.json(auto_data)  # Puedes quitar esto luego, es solo para ver la data
        else:
            st.info("Aún no existen análisis automáticos generados.")
    else:
        st.warning("No se pudo cargar el análisis automático.")
except Exception as e:
    st.error(f"No se pudo conectar al backend: {e}")


# -----------------------------------------------------
# CABECERA
# -----------------------------------------------------
st.title("🚦 SITC - Sistema Inteligente de Tránsito Comunal")
st.markdown(
    "#### Panel de Análisis Inteligente del Tránsito en Tiempo Casi Real"
)

st.markdown("---")

# -----------------------------------------------------
# SUBIDA DE ARCHIVO
# -----------------------------------------------------
st.markdown("### 📂 Cargar datos de tránsito")
uploaded_file = st.file_uploader(
    "Sube un archivo CSV para analizar (ej: hora, velocidad, flujo, calle, lat, lon)",
    type=["csv"]
)

if uploaded_file:
    # Mostrar tabla inicial
    df = pd.read_csv(uploaded_file)
    st.markdown("#### Vista rápida de los datos cargados")
    st.dataframe(df.head(), use_container_width=True)

    st.markdown("### ⚙ Enviando datos al motor de análisis...")
    # -----------------------------------------------------
    # LLAMADO AL BACKEND
    # -----------------------------------------------------
    try:
        response = requests.post(
            "http://127.0.0.1:8000/analysis/trafico",
            json=df.to_dict(orient="list")
        )
    except Exception as e:
        st.error(f"Error al conectar con el backend: {e}")
        st.stop()

    if response.status_code != 200:
        st.error(f"El backend respondió con error: {response.status_code}")
        st.stop()

    resultado = response.json()
    st.success("✔ Análisis completado")

    # -----------------------------------------------------
    # FILA DE KPIs PRINCIPALES
    # -----------------------------------------------------
    st.markdown("### 📊 Indicadores principales")

    col1, col2, col3 = st.columns(3)
    col1.metric("Total de Registros", resultado.get("total_registros", 0))
    col2.metric(
        "Horas Punta Detectadas",
        ", ".join(str(x) for x in resultado.get("horas_punta_detectadas", [])) or "N/D"
    )
    col3.metric("Cantidad de Calles Críticas", len(resultado.get("calles_mas_criticas", [])))

    st.markdown("---")

    # -----------------------------------------------------
    # RESUMEN DEL ESTADO DEL TRÁNSITO
    # -----------------------------------------------------
    st.markdown("### 🛰️ Resumen del estado del tránsito")

    congestion_dict = resultado.get("congestion_por_registro", {})
    alta = congestion_dict.get("ALTA", 0)
    media = congestion_dict.get("MEDIA", 0)
    baja = congestion_dict.get("BAJA", 0)

    if alta > 0:
        st.warning(
            f"⚠ Se detecta **congestión ALTA** en varios registros "
            f"({alta} tramos con nivel crítico)."
        )
    elif media > 0:
        st.info(
            f"ℹ El tránsito se encuentra mayormente en nivel **MEDIO**, "
            f"con {media} tramos afectados."
        )
    else:
        st.success("✅ El tránsito se encuentra mayoritariamente en nivel **BAJO**.")

    # -----------------------------------------------------
    # TABLA DE CALLES CRÍTICAS
    # -----------------------------------------------------
    st.markdown("### 🛣️ Calles más críticas (Top)")

    calles_criticas = resultado.get("calles_mas_criticas", [])
    if calles_criticas and calles_criticas != ["No disponible"]:
        st.table(pd.DataFrame(calles_criticas, columns=["Calle"]))
    else:
        st.write("No se pudo determinar el ranking de calles críticas con los datos actuales.")

    # -----------------------------------------------------
    # DISTRIBUCIÓN DE CONGESTIÓN (JSON SIMPLE)
    # -----------------------------------------------------
    st.markdown("### 🔥 Distribución de niveles de congestión")
    st.json(congestion_dict)

    st.markdown("---")
    st.markdown("## 📈 Visualizaciones")

    # -----------------------------------------------------
    # GRÁFICO 1: FLUJO POR HORA
    # -----------------------------------------------------
    try:
        df_plot = df.copy()
        if "hora" in df_plot.columns and "flujo" in df_plot.columns:
            df_plot["hora"] = df_plot["hora"].astype(int)
            flujo_hora = df_plot.groupby("hora")["flujo"].mean().reset_index()

            fig1 = px.line(
                flujo_hora,
                x="hora",
                y="flujo",
                markers=True,
                title="Flujo promedio por hora"
            )
            st.plotly_chart(fig1, use_container_width=True)
        else:
            st.warning("No se pudo generar el gráfico de flujo por hora (faltan columnas 'hora' o 'flujo').")
    except Exception as e:
        st.warning(f"No se pudo generar el gráfico de flujo por hora. Detalle: {e}")

    # -----------------------------------------------------
    # GRÁFICO 2: DISTRIBUCIÓN DE CONGESTIÓN (PIE CHART)
    # -----------------------------------------------------
    try:
        if congestion_dict:
            labels = list(congestion_dict.keys())
            values = list(congestion_dict.values())

            fig2 = px.pie(
                names=labels,
                values=values,
                title="Distribución de los niveles de congestión",
                hole=0.3
            )
            st.plotly_chart(fig2, use_container_width=True)
        else:
            st.warning("No hay datos suficientes para la distribución de congestión.")
    except Exception as e:
        st.warning(f"No se pudo generar el gráfico de congestión. Detalle: {e}")

    # -----------------------------------------------------
    # GRÁFICO 3: CALLES CRÍTICAS (BARRAS)
    # -----------------------------------------------------
    try:
        if calles_criticas and calles_criticas != ["No disponible"]:
            df_calles = pd.DataFrame(calles_criticas, columns=["Calle"])
            df_calles["Índice de Criticidad"] = 1  # solo para mostrar barra

            fig3 = px.bar(
                df_calles,
                x="Calle",
                y="Índice de Criticidad",
                title="Calles más críticas (Top)"
            )
            st.plotly_chart(fig3, use_container_width=True)
        else:
            st.warning("No se pudo generar el gráfico de calles críticas.")
    except Exception as e:
        st.warning(f"No se pudo generar el gráfico de calles críticas. Detalle: {e}")

    # -----------------------------------------------------
    # 🗺️ HEATMAP PROFESIONAL (FOLIUM)
    # -----------------------------------------------------
    from streamlit_folium import st_folium
    import folium
    from folium.plugins import HeatMap

    st.markdown("## 🌎 Mapa de congestión (Heatmap de Santiago)")

    if {"lat", "lon", "nivel_congestion"}.issubset(df.columns):

        # Mapa centrado en Santiago
        mapa = folium.Map(location=[-33.45, -70.66], zoom_start=12, tiles="cartodbpositron")

        # Convertir nivel de congestión a número
        df_heat = df.copy()
        df_heat["nivel_num"] = df_heat["nivel_congestion"].map({
            "ALTA": 3,
            "MEDIA": 2,
            "BAJA": 1
        })

        # Crear lista para el HeatMap
        heat_data = df_heat[["lat", "lon", "nivel_num"]].values.tolist()

        HeatMap(
            heat_data,
            radius=18,
            blur=15,
            max_zoom=1,
        ).add_to(mapa)

        st_folium(mapa, width=900, height=500)

    else:
        st.info("""
        Para ver el mapa Heatmap debes incluir en tu CSV las siguientes columnas:

        • lat  
        • lon  
        • nivel_congestion (ALTA, MEDIA, BAJA)
        """)

else:
    st.info("Sube un archivo CSV para comenzar el análisis.")
