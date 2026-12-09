from pathlib import Path

import numpy as np
import pandas as pd
import streamlit as st

CARPETA = Path(__file__).parent
DISTANCIA_MAXIMA_KM = 5
POBLACION_MINIMA = 200
RADIO_TIERRA_KM = 6371.0

ROJO = "#d62728"
AZUL = "#1f77b4"
VERDE = "#2ca02c"
AMARILLO = "#ffc400"

st.set_page_config(page_title="¿Dónde pongo la próxima preparatoria?")


@st.cache_data
def cargar_datos() -> tuple[pd.DataFrame, pd.DataFrame]:
    localidades = pd.read_csv(CARPETA / "localidades_yucatan.csv")
    preparatorias = pd.read_csv(CARPETA / "preparatorias_yucatan.csv")
    return localidades, preparatorias


def haversine_km(lat1, lon1, lat2, lon2):
    """Distancia en km sobre la superficie de la Tierra entre dos puntos."""
    lat1, lon1, lat2, lon2 = map(np.radians, (lat1, lon1, lat2, lon2))
    a = (
        np.sin((lat2 - lat1) / 2) ** 2
        + np.cos(lat1) * np.cos(lat2) * np.sin((lon2 - lon1) / 2) ** 2
    )
    return 2 * RADIO_TIERRA_KM * np.arcsin(np.sqrt(a))


st.title("¿Dónde pongo la próxima preparatoria?")

localidades, preparatorias = cargar_datos()

candidatas = localidades[localidades["poblacion"] >= POBLACION_MINIMA]
etiquetas = candidatas["localidad"] + ", " + candidatas["municipio"]

radio_km = st.slider(
    "Una prepa queda lejos a partir de (km)",
    min_value=1,
    max_value=20,
    value=DISTANCIA_MAXIMA_KM,
    key="radio_km",
)

eleccion = st.selectbox(
    f"Localidad donde pondrías la prepa nueva ({POBLACION_MINIMA} habitantes o más)",
    options=candidatas.index,
    format_func=lambda i: etiquetas[i],
    index=None,
    placeholder="Escribe o elige una localidad",
    key="prepa_nueva",
)

# Distancia de cada localidad a la prepa más cercana, con y sin la prepa nueva.
km_nuevo = localidades["km_prepa"]
if eleccion is not None:
    sitio = localidades.loc[eleccion]
    km_a_nueva = haversine_km(
        localidades["lat"], localidades["lon"], sitio["lat"], sitio["lon"]
    )
    km_nuevo = np.minimum(localidades["km_prepa"], km_a_nueva)

lejos_hoy = localidades["km_prepa"] > radio_km
lejos_nuevo = km_nuevo > radio_km
acercadas = lejos_hoy & ~lejos_nuevo

jovenes_hoy = int(localidades.loc[lejos_hoy, "jovenes_15a17"].sum())
jovenes_nuevo = int(localidades.loc[lejos_nuevo, "jovenes_15a17"].sum())
jovenes_acercados = jovenes_hoy - jovenes_nuevo

st.caption(f"Jóvenes de 15 a 17 años que viven a más de {radio_km} km de una prepa")
with st.container(horizontal=True):
    st.metric("Lejos hoy", f"{jovenes_hoy:,}", border=True)
    st.metric("Lejos con la prepa nueva", f"{jovenes_nuevo:,}", border=True)
    st.metric("Jóvenes que acercaste", f"{jovenes_acercados:,}", border=True)

leyenda = [
    f":red[**●**] Localidades a más de {radio_km} km "
    f"({int(lejos_nuevo.sum()):,})",
    f":blue[**●**] Preparatorias ({len(preparatorias):,})",
]
if eleccion is not None:
    leyenda += [
        f":green[**●**] Localidades que acercaste ({int(acercadas.sum()):,})",
        f":yellow[**●**] Prepa nueva en {etiquetas[eleccion]}",
    ]
st.markdown("  \n".join(leyenda))

capas = [
    localidades.loc[lejos_nuevo, ["lat", "lon"]].assign(color=ROJO, tamano=400),
    localidades.loc[acercadas, ["lat", "lon"]].assign(color=VERDE, tamano=400),
    preparatorias[["lat", "lon"]].assign(color=AZUL, tamano=600),
]
if eleccion is not None:
    capas.append(localidades.loc[[eleccion], ["lat", "lon"]].assign(color=AMARILLO, tamano=1500))
puntos = pd.concat(capas, ignore_index=True)

st.map(
    puntos,
    color="color",
    size="tamano",
    alt=(
        f"Mapa de Yucatán: localidades a más de {radio_km} km de una prepa en rojo, "
        "localidades que acercaste en verde, preparatorias en azul y "
        "la prepa nueva en amarillo"
    ),
)
