"""Elementos compartidos por las páginas de la aplicación."""
import streamlit as st

import triaje

REPOSITORIO = 'https://github.com/SofiaMorenoT/ckd-triaje-prototipo'
COLOR_ACCION = {0: '#2e7d4f', 1: '#c77700', 2: '#c62828', -1: '#52514e'}


@st.cache_data
def modelo():
    return triaje.cargar_modelo()


def configurar(titulo):
    """La configuración de la página se hace una vez en Inicio.py (st.navigation)."""
    return None


def aviso():
    st.caption('⚠️ Prototipo académico (CRISP-DM, Universidad del Cauca). Entrenado con un dataset sintético: '
               'no debe usarse para decisiones clínicas.')


def tarjeta_accion(grupo, accion, detalle=''):
    color = COLOR_ACCION.get(int(grupo), '#52514e')
    st.markdown(
        f"<div style='border-left:6px solid {color};background:#f8f9fb;padding:14px 18px;border-radius:6px;margin:4px 0 12px 0'>"
        f"<div style='font-size:0.8rem;color:#52514e;text-transform:uppercase;letter-spacing:.04em'>Acción de triaje</div>"
        f"<div style='font-size:1.35rem;font-weight:700;color:{color};margin-top:2px'>{accion}</div>"
        f"<div style='font-size:0.9rem;color:#33322f;margin-top:4px'>{detalle}</div></div>", unsafe_allow_html=True)


def pie():
    st.divider()
    st.caption(f'Sofía Moreno Trullo · Juan Felipe Ramírez Salazar — Proyecto CRISP-DM de minería de datos · '
               f'[Código y notebooks]({REPOSITORIO})')
