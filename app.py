import json
from pathlib import Path
import streamlit as st
import streamlit.components.v1 as components

from motor_campus import MotorCampus
from mod_cena_base import ModuloCenaBase
from mod_visualizador_3d import gerar_html_cena_3d

st.set_page_config(page_title="Campus IFCE 3D", layout="wide")
st.title("Campus IFCE 3D")

# Carrega a cena base apenas para o motor manter a referência de coordenadas
motor = MotorCampus("planta_campus_leve.json")
motor.carregar()
motor.registrar_modulo(ModuloCenaBase(altura_parede_padrao=3.0))
cena = motor.construir_cena()

# Carrega a base vetorizada do Google Maps
base_mapa = None
caminho_mapa = Path("base_mapa_google.json")
if caminho_mapa.exists():
    with open(caminho_mapa, "r", encoding="utf-8") as f:
        base_mapa = json.load(f)

html_3d = gerar_html_cena_3d(
    cena,
    altura_px=720,
    mostrar_paredes_base=False,
    base_mapa=base_mapa,
)
components.html(html_3d, height=725, scrolling=False)
