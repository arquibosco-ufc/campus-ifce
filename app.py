import streamlit as st
from motor_campus import MotorCampus
from mod_cena_base import ModuloCenaBase

st.set_page_config(page_title="Campus IFCE 3D", layout="wide")
st.title("Base da Cena Carregada")

motor = MotorCampus("planta_campus_leve.json")
motor.carregar()
motor.registrar_modulo(ModuloCenaBase(altura_parede_padrao=3.0))

cena = motor.construir_cena()

col1, col2, col3 = st.columns(3)
col1.metric("Pisos", len(cena["pisos"]))
col2.metric("Paredes", len(cena["paredes"]))
col3.metric("Portas", len(cena["portas"]))
