import streamlit as st
import streamlit.components.v1 as components

from motor_campus import MotorCampus
from mod_cena_base import ModuloCenaBase
from mod_visualizador_3d import gerar_html_cena_3d

st.set_page_config(page_title="Campus IFCE 3D", layout="wide")
st.title("Campus IFCE 3D — Base da Cena")

with st.sidebar:
    st.header("Configurações da Cena")
    altura_parede = st.slider(
        "Altura padrão das paredes (m)",
        min_value=2.0,
        max_value=6.0,
        value=3.0,
        step=0.2,
    )
    mostrar_paredes = st.checkbox("Mostrar paredes da planta base", value=False)

motor = MotorCampus("planta_campus_leve.json")
motor.carregar()
motor.registrar_modulo(ModuloCenaBase(altura_parede_padrao=altura_parede))

cena = motor.construir_cena()

col1, col2, col3 = st.columns(3)
col1.metric("Pisos", len(cena["pisos"]))
col2.metric("Paredes", len(cena["paredes"]))
col3.metric("Portas", len(cena["portas"]))

html_3d = gerar_html_cena_3d(cena, altura_px=620, mostrar_paredes_base=mostrar_paredes)
components.html(html_3d, height=625, scrolling=False)
