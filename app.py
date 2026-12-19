import base64
import json
from pathlib import Path
import streamlit as st
import streamlit.components.v1 as components

from motor_campus import MotorCampus
from mod_cena_base import ModuloCenaBase
from mod_visualizador_3d import gerar_html_cena_3d

st.set_page_config(page_title="Campus IFCE 3D", layout="wide")
st.title("Campus IFCE 3D")

motor = MotorCampus("planta_campus_leve.json")
motor.carregar()
motor.registrar_modulo(ModuloCenaBase(altura_parede_padrao=3.0))
cena = motor.construir_cena()

# Carrega automaticamente qualquer bloco real exportado do Revit (ex.: b1.glb, b15.glb)
modelos_glb = {}
pasta_glb = Path("modelos_glb")
if pasta_glb.exists():
    for arq in pasta_glb.glob("*.glb"):
        chave = arq.stem.lower()  # ex.: "b1", "b15"
        dados_b64 = base64.b64encode(arq.read_bytes()).decode("ascii")
        modelos_glb[chave] = f"data:model/gltf-binary;base64,{dados_b64}"

html_3d = gerar_html_cena_3d(
    cena,
    altura_px=720,
    mostrar_paredes_base=False,
    modelos_glb=modelos_glb,
)
components.html(html_3d, height=725, scrolling=False)
