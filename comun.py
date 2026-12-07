"""Elementos compartidos por las páginas de la aplicación: estilo, encabezados, tarjetas y pie."""
import base64

import streamlit as st

import triaje

REPOSITORIO = 'https://github.com/SofiaMorenoT/ckd-triaje-prototipo'

# Paleta (turquesa clínico)
TURQUESA = '#14a4b8'
TURQUESA_OSCURO = '#0b8396'
TURQUESA_CLARO = '#cfecf1'
FONDO_CLARO = '#eef6f8'
TINTA = '#23304a'
TINTA_SUAVE = '#5b6b80'
NARANJA = '#f08a4b'
COLOR_ACCION = {0: '#2e9e6b', 1: '#e08a1e', 2: '#d64b3b', -1: '#6b7787'}

AVISO = ('Prototipo académico (CRISP-DM, Universidad del Cauca). Entrenado con un dataset sintético: '
         'no debe usarse para decisiones clínicas.')

CSS = f"""
<style>
[data-testid="stHeader"] {{ background: transparent; }}
[data-testid="stMainBlockContainer"] {{ max-width: 1180px; padding-top: 2.2rem; padding-bottom: 3rem; }}
h1, h2, h3, h4 {{ color: {TINTA}; letter-spacing: -0.01em; }}
[data-testid="stHeaderActionElements"] {{ display: none; }}

/* Encabezado de cada página */
.enc {{ background: linear-gradient(120deg, {FONDO_CLARO} 0%, #e3f3f6 60%, #d7eff3 100%); border-radius: 22px;
        padding: 30px 36px 26px; margin-bottom: 22px; position: relative; overflow: hidden; }}
.enc::after {{ content: ''; position: absolute; right: -60px; top: -60px; width: 220px; height: 220px; border-radius: 50%;
               background: radial-gradient(circle, rgba(20,164,184,.16) 0%, rgba(20,164,184,0) 70%); }}
.enc h1 {{ font-size: 2.1rem; margin: 10px 0 6px; padding: 0; }}
.enc p {{ color: {TINTA_SUAVE}; font-size: 1.02rem; max-width: 760px; margin: 0; }}
.pill {{ display: inline-flex; align-items: center; gap: 8px; background: #fff; color: {TURQUESA_OSCURO}; border-radius: 999px;
         padding: 5px 14px; font-size: .78rem; font-weight: 600; letter-spacing: .04em; text-transform: uppercase;
         box-shadow: 0 2px 8px rgba(11,131,150,.10); }}
.pill i {{ width: 7px; height: 7px; border-radius: 50%; background: {TURQUESA}; display: inline-block; }}
.aviso {{ margin-top: 14px; font-size: .8rem; color: {TINTA_SUAVE}; display: flex; gap: 8px; align-items: center; }}
.aviso b {{ color: #b0612a; font-weight: 600; }}
.ico-aviso {{ width: 16px; height: 16px; flex: none; }}

/* Tarjetas de métricas, formularios y tablas */
[data-testid="stMetric"] {{ background: #fff; border: 1px solid #e1eef1; border-radius: 16px; padding: 16px 18px;
                            box-shadow: 0 6px 18px rgba(20, 80, 100, .06); }}
[data-testid="stMetricValue"] {{ color: {TURQUESA_OSCURO}; font-family: Poppins, sans-serif; font-weight: 600; }}
[data-testid="stMetricLabel"] p {{ color: {TINTA_SUAVE}; font-weight: 500; }}
[data-testid="stForm"] {{ background: #fff; border: 1px solid #e1eef1; border-radius: 18px; padding: 22px 22px 16px;
                          box-shadow: 0 10px 28px rgba(20, 80, 100, .07); }}
[data-testid="stDataFrame"], [data-testid="stVegaLiteChart"], [data-testid="stArrowVegaLiteChart"] {{ border-radius: 14px; }}
[data-testid="stExpander"] details {{ border-radius: 14px; background: #fff; }}
.stButton button, .stDownloadButton button, [data-testid="stFormSubmitButton"] button {{ font-weight: 600; }}

/* Secciones */
.titulo-seccion {{ display: flex; flex-direction: column; gap: 4px; margin: 26px 0 12px; }}
.titulo-seccion span {{ color: {TURQUESA_OSCURO}; font-size: .78rem; font-weight: 600; letter-spacing: .08em; text-transform: uppercase; }}
.titulo-seccion h3 {{ margin: 0; padding: 0; font-size: 1.45rem; }}

/* Tarjeta de acción de triaje */
.accion {{ background: #fff; border-radius: 16px; padding: 16px 20px; margin: 6px 0 14px; border: 1px solid #e1eef1;
           box-shadow: 0 8px 22px rgba(20, 80, 100, .07); display: flex; gap: 14px; align-items: flex-start; }}
.accion .punto {{ width: 14px; height: 14px; border-radius: 50%; margin-top: 8px; flex: none; }}
.accion small {{ display: block; font-size: .74rem; letter-spacing: .06em; text-transform: uppercase; color: {TINTA_SUAVE}; font-weight: 600; }}
.accion strong {{ display: block; font-family: Poppins, sans-serif; font-size: 1.3rem; font-weight: 600; margin-top: 2px; }}
.accion p {{ margin: 4px 0 0; font-size: .92rem; color: #3d4a60; }}

/* Pie */
.pie {{ margin-top: 40px; padding: 18px 22px; border-radius: 16px; background: {FONDO_CLARO}; color: {TINTA_SUAVE};
        font-size: .84rem; display: flex; justify-content: space-between; gap: 12px; flex-wrap: wrap; }}
.pie a {{ color: {TURQUESA_OSCURO}; font-weight: 600; text-decoration: none; }}

/* Menú lateral */
[data-testid="stSidebarNav"] a {{ border-radius: 10px; }}
[data-testid="stSidebarNav"] [data-testid="stIconMaterial"] {{ color: {TURQUESA}; }}
[data-testid="stSidebarNav"] a[aria-current="page"] {{ background: {TURQUESA_CLARO}; }}
[data-testid="stSidebarNav"] a[aria-current="page"] span {{ color: {TURQUESA_OSCURO}; font-weight: 600; }}
</style>
"""


@st.cache_data
def modelo():
    return triaje.cargar_modelo()


def estilo():
    """Aplica la hoja de estilo común (se llama una vez desde Inicio.py)."""
    st.html(CSS)


def configurar(titulo):
    """La configuración de la página se hace una vez en Inicio.py (st.navigation)."""
    return None


ICONO_AVISO = ('<img class="ico-aviso" alt="" src="data:image/svg+xml;base64,' + base64.b64encode(
    b'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#c0671f" stroke-width="2" '
    b'stroke-linecap="round" stroke-linejoin="round"><path d="M10.3 3.9 1.8 18a2 2 0 0 0 1.7 3h17a2 2 0 0 0 1.7-3L13.7 3.9a2 2 0 0 0-3.4 0z"/>'
    b'<path d="M12 9v4M12 17h.01"/></svg>').decode() + '">')


def aviso_html():
    return f'<div class="aviso">{ICONO_AVISO}<span><b>Prototipo académico.</b> {AVISO.split(". ", 1)[1]}</span></div>'


def aviso():
    st.html(aviso_html())


def encabezado(etiqueta, titulo, texto=''):
    st.html(f'<div class="enc"><span class="pill"><i></i>{etiqueta}</span><h1>{titulo}</h1>'
            f'<p>{texto}</p>{aviso_html()}</div>')


def seccion(etiqueta, titulo):
    st.html(f'<div class="titulo-seccion"><span>{etiqueta}</span><h3>{titulo}</h3></div>')


def tarjeta_accion(grupo, accion, detalle=''):
    color = COLOR_ACCION.get(int(grupo), '#6b7787')
    st.html(f"<div class='accion' style='border-left:6px solid {color}'><span class='punto' style='background:{color}'></span>"
            f"<div><small>Acción de triaje</small><strong style='color:{color}'>{accion}</strong><p>{detalle}</p></div></div>")


def pie():
    st.html(f"<div class='pie'><span>Sofía Moreno Trullo · Juan Felipe Ramírez Salazar — Proyecto CRISP-DM de minería de datos, "
            f"Universidad del Cauca</span><a href='{REPOSITORIO}' target='_blank'>Código y notebooks en GitHub →</a></div>")
