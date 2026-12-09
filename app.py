from pathlib import Path

import numpy as np
import pandas as pd
import streamlit as st

CARPETA = Path(__file__).parent
DISTANCIA_MAXIMA_KM = 5
ROJO = "#d62728"
AZUL = "#1f77b4"

st.set_page_config(page_title="¿Dónde pongo la próxima preparatoria?")


@st.cache_data
def cargar_datos() -> tuple[pd.DataFrame, pd.DataFrame]:
    localidades = pd.read_csv(CARPETA / "localidades_yucatan.csv")
    preparatorias = pd.read_csv(CARPETA / "preparatorias_yucatan.csv")
    return localidades, preparatorias


st.title("¿Dónde pongo la próxima preparatoria?")

localidades, preparatorias = cargar_datos()

lejanas = localidades[localidades["km_prepa"] > DISTANCIA_MAXIMA_KM]

st.markdown(
    f":red[**●**] {len(lejanas):,} localidades a más de {DISTANCIA_MAXIMA_KM} km "
    f"de una preparatoria  \n"
    f":blue[**●**] {len(preparatorias):,} preparatorias"
)

puntos = pd.concat(
    [
        lejanas[["lat", "lon"]].assign(color=ROJO),
        preparatorias[["lat", "lon"]].assign(color=AZUL),
    ],
    ignore_index=True,
)
puntos["tamano"] = np.where(puntos["color"] == AZUL, 600, 400)

st.map(
    puntos,
    color="color",
    size="tamano",
    alt=(
        f"Mapa de Yucatán: localidades a más de {DISTANCIA_MAXIMA_KM} km "
        "de una preparatoria en rojo y preparatorias en azul"
    ),
)
