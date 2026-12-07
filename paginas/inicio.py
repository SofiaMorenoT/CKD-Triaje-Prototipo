import base64

import pandas as pd
import streamlit as st

import triaje
from comun import (COLOR_ACCION, FONDO_CLARO, TINTA, TINTA_SUAVE, TURQUESA, TURQUESA_OSCURO, aviso_html, modelo, pie,
                   seccion)

M = modelo()
met = M['metricas_prueba_ruido10']
umbral = M['triaje']['umbral_zona_de_duda']
coma = lambda x, d=1: f'{x:.{d}f}'.replace('.', ',')

# Paciente de ejemplo para la ilustración (predicción real del modelo)
ej = triaje.puntuar(pd.DataFrame([dict(zip([v['columna'] for v in M['variables']], [15, 122, 80, 12.5, 41]))]), M).iloc[0]

st.html(f"""<style>
.st-key-hero {{ background: linear-gradient(115deg, {FONDO_CLARO} 0%, #e4f4f7 55%, #d4eef3 100%); border-radius: 28px;
               padding: 38px 42px 34px; position: relative; overflow: hidden; }}
.st-key-hero h1 {{ font-size: 2.5rem; line-height: 1.15; margin: 14px 0 12px; padding: 0; }}
.st-key-hero h1 em {{ font-style: normal; color: {TURQUESA_OSCURO}; }}
.st-key-hero p.intro {{ color: {TINTA_SUAVE}; font-size: 1.05rem; line-height: 1.6; margin: 0 0 6px; max-width: 520px; }}
.st-key-cta1 a, .st-key-cta2 a {{ border-radius: 999px !important; padding: 9px 22px !important; justify-content: center; }}
.st-key-cta1 a {{ background: {TURQUESA_OSCURO}; box-shadow: 0 8px 20px rgba(11,131,150,.28); }}
.st-key-cta1 a span, .st-key-cta1 a p {{ color: #fff !important; font-weight: 600; }}
.st-key-cta2 a {{ background: #fff; border: 1.5px solid {TURQUESA}; }}
.st-key-cta2 a span, .st-key-cta2 a p {{ color: {TURQUESA_OSCURO} !important; font-weight: 600; }}
.stats {{ display: grid; grid-template-columns: repeat(4, 1fr); margin: 30px 0 8px; }}
.stats div {{ text-align: center; padding: 6px 10px; border-left: 1px solid #e1eef1; }}
.stats div:first-child {{ border-left: none; }}
.stats b {{ display: block; font-family: Poppins, sans-serif; font-weight: 600; font-size: 2.3rem; color: {TURQUESA}; line-height: 1.1; }}
.stats span {{ color: {TINTA_SUAVE}; font-size: .9rem; }}
.st-key-franja {{ background: linear-gradient(120deg, #19b0c6 0%, {TURQUESA_OSCURO} 100%); border-radius: 26px;
                 padding: 34px 36px 30px; margin-top: 26px; }}
.franja-tit {{ display: grid; grid-template-columns: 1fr 1fr; gap: 30px; align-items: center; margin-bottom: 10px; }}
.franja-tit span {{ color: #d9f5f9; font-size: .78rem; font-weight: 600; letter-spacing: .08em; text-transform: uppercase; }}
.franja-tit h2 {{ color: #fff; font-size: 1.9rem; margin: 4px 0 0; padding: 0; line-height: 1.2; }}
.franja-tit p {{ color: #e6f8fb; margin: 0; font-size: .98rem; line-height: 1.55; }}
[class*="st-key-serv"] {{ background: #fff; border-radius: 18px; padding: 22px 20px 12px; min-height: 272px;
                         box-shadow: 0 14px 30px rgba(6, 70, 82, .18); }}
.serv .ico {{ width: 52px; height: 52px; border-radius: 14px; background: {FONDO_CLARO}; display: grid; place-items: center; }}
.serv h4 {{ font-size: 1.08rem; margin: 14px 0 6px; padding: 0; }}
.serv p {{ color: {TINTA_SUAVE}; font-size: .9rem; line-height: 1.5; margin: 0; }}
[class*="st-key-serv"] [data-testid="stPageLink"] a {{ padding-left: 0; }}
[class*="st-key-serv"] [data-testid="stPageLink"] a span, [class*="st-key-serv"] [data-testid="stPageLink"] a p {{ color: {TURQUESA_OSCURO}; font-weight: 600; }}
.paso {{ background: #fff; border: 1px solid #e1eef1; border-radius: 18px; padding: 20px 22px; height: 100%;
         box-shadow: 0 8px 22px rgba(20, 80, 100, .05); }}
.paso .n {{ width: 34px; height: 34px; border-radius: 50%; background: {TURQUESA_OSCURO}; color: #fff; display: grid; place-items: center;
           font-family: Poppins, sans-serif; font-weight: 600; }}
.paso h4 {{ font-size: 1.05rem; margin: 12px 0 6px; padding: 0; }}
.paso p, .paso li {{ color: {TINTA_SUAVE}; font-size: .9rem; line-height: 1.5; margin: 0; }}
.paso ul {{ margin: 0; padding-left: 18px; }}
.reglas {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 16px; margin-top: 16px; }}
.regla {{ border-radius: 16px; padding: 16px 18px; background: #fff; border: 1px solid #e1eef1; display: flex; gap: 12px; align-items: flex-start; }}
.regla .d {{ width: 12px; height: 12px; border-radius: 50%; margin-top: 6px; flex: none; }}
.regla small {{ color: {TINTA_SUAVE}; font-size: .78rem; font-weight: 600; letter-spacing: .05em; text-transform: uppercase; }}
.regla b {{ display: block; color: {TINTA}; font-size: .98rem; margin-top: 2px; font-weight: 600; }}
.ilus {{ position: relative; max-width: 480px; margin: 0 auto; }}
.ilus img.fondo {{ width: 100%; display: block; }}
.flot {{ position: absolute; background: #fff; border-radius: 16px; padding: 12px 16px; box-shadow: 0 14px 30px rgba(11, 95, 109, .16); }}
.flot small {{ display: block; color: {TINTA_SUAVE}; font-size: .7rem; font-weight: 600; letter-spacing: .07em; text-transform: uppercase; }}
.flot b {{ font-family: Poppins, sans-serif; font-weight: 600; font-size: 1.2rem; color: {TINTA}; }}
.f1 {{ left: -4%; top: 9%; width: 44%; }}
.f1 .fila {{ display: flex; justify-content: space-between; align-items: baseline; gap: 10px; margin: 2px 0 8px; white-space: nowrap; }}
.f1 em {{ font-style: normal; font-family: Poppins, sans-serif; font-weight: 600; color: {TURQUESA_OSCURO}; }}
.f1 .barra {{ height: 7px; border-radius: 4px; background: #e3f1f4; overflow: hidden; }}
.f1 .barra span {{ display: block; height: 100%; background: {TURQUESA}; border-radius: 4px; }}
.f2 {{ right: -2%; bottom: 7%; display: flex; gap: 12px; align-items: center; }}
.f2 .d {{ width: 13px; height: 13px; border-radius: 50%; flex: none; }}
.f2 b {{ font-size: 1.02rem; }}
.serv .ico img {{ width: 28px; height: 28px; }}
@media (max-width: 900px) {{ .stats, .reglas {{ grid-template-columns: 1fr 1fr; }} }}
@media (max-width: 640px) {{
  .st-key-hero {{ padding: 26px 20px; }} .st-key-hero h1 {{ font-size: 2rem; }}
  .st-key-franja {{ padding: 26px 18px; }} .franja-tit, .reglas {{ grid-template-columns: 1fr; gap: 10px; }}
  [class*="st-key-serv"] {{ min-height: 0; }} .f1 {{ width: 56%; left: 0; }} .f1 .fila {{ white-space: nowrap; gap: 8px; }}
}}
</style>""")


def svg_img(svg, clase='', alt=''):
    """Las imágenes SVG se insertan como data URI (st.html no admite etiquetas <svg>)."""
    datos = base64.b64encode(svg.encode('utf-8')).decode()
    return f'<img class="{clase}" src="data:image/svg+xml;base64,{datos}" alt="{alt}">'


def ilustracion():
    """Ilustración original: riñones estilizados y dos tarjetas con la predicción real de un paciente de ejemplo."""
    color = COLOR_ACCION[int(ej['grupo_triaje'])]
    corta = {0: 'Sin panel', 1: 'Panel programado', 2: 'Derivación prioritaria'}[int(ej['grupo_triaje'])]
    rinon = 'M70,12 C32,6 8,40 10,76 C12,114 40,138 68,131 C88,126 91,107 79,97 C69,89 67,74 75,64 C87,50 98,31 70,12 Z'
    brillo = '<path d="M58,62 C50,66 46,74 50,82" stroke="#fff" stroke-width="4" fill="none" stroke-linecap="round" opacity=".7"/>'
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 460 400">
  <defs><linearGradient id="gr" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#3cc6d8"/><stop offset="1" stop-color="{TURQUESA_OSCURO}"/></linearGradient></defs>
  <circle cx="230" cy="200" r="172" fill="#cdebf1"/>
  <circle cx="230" cy="200" r="130" fill="#e8f6f9"/>
  <circle cx="392" cy="70" r="10" fill="#9fdce6"/><circle cx="58" cy="318" r="7" fill="#9fdce6"/>
  <path d="M200,212 C214,236 222,262 224,300 M260,212 C246,236 238,262 236,300" stroke="#8fd5e0" stroke-width="7" fill="none" stroke-linecap="round"/>
  <rect x="210" y="292" width="40" height="30" rx="14" fill="#8fd5e0"/>
  <g transform="translate(108,100) scale(1.2)"><path d="{rinon}" fill="url(#gr)"/>{brillo}</g>
  <g transform="translate(352,100) scale(-1.2,1.2)"><path d="{rinon}" fill="url(#gr)"/>{brillo}</g>
</svg>"""
    p = 100 * ej['probabilidad']
    return f"""<div class="ilus">{svg_img(svg, 'fondo', 'Ilustración de dos riñones')}
<div class="flot f1"><small>Etapa estimada</small><div class="fila"><b>{ej['etapa_estimada']}</b><em>{coma(p, 1)} %</em></div>
<div class="barra"><span style="width:{p:.0f}%"></span></div></div>
<div class="flot f2"><span class="d" style="background:{color}"></span><div><small>Acción de triaje</small><b style="color:{color}">{corta}</b></div></div>
</div>"""


ICONOS = {
    'consulta': '<path d="M9 4v6a5 5 0 0 0 10 0V4M7 4h4M17 4h4M14 15v2a5 5 0 0 0 10 0v-3"/><circle cx="24" cy="12" r="2.5"/>',
    'lote': '<rect x="6" y="5" width="18" height="22" rx="3"/><path d="M11 5V3h8v2M10 12h10M10 17h10M10 22h6"/>',
    'monitoreo': '<path d="M4 25h24M7 20l6-7 5 4 8-10"/><circle cx="26" cy="7" r="1.6"/>',
    'modelo': '<path d="M8 4h11l6 6v18H8z"/><path d="M19 4v6h6M12 16h9M12 21h9"/>',
}


def icono(nombre):
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="28" height="28" viewBox="0 0 30 30" fill="none" stroke="{TURQUESA_OSCURO}" '
           f'stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{ICONOS[nombre]}</svg>')
    return f'<div class="ico">{svg_img(svg)}</div>'


# ------------------------------------------------------------------ Portada
with st.container(key='hero'):
    izq, der = st.columns([1.12, 1], vertical_alignment='center', gap='large')
    with izq:
        st.html(f"""<span class="pill"><i></i>Soporte a la decisión clínica</span>
<h1>Triaje temprano de la <em>enfermedad renal crónica</em></h1>
<p class="intro">Con 5 datos de la consulta y del laboratorio básico, el modelo estima la etapa de la CKD <b>antes</b> de pedir el
panel de función renal y sugiere a quién pedírselo y a quién derivar con prioridad a nefrología.</p>""")
        with st.container(horizontal=True, gap='small'):
            with st.container(key='cta1', width='content'):
                st.page_link('paginas/prediccion.py', label='Evaluar un paciente', icon=':material/stethoscope:', width='content')
            with st.container(key='cta2', width='content'):
                st.page_link('paginas/prediccion_por_lote.py', label='Subir la agenda', icon=':material/upload_file:', width='content')
        st.html(aviso_html())
    with der:
        st.html(ilustracion())

st.html(f"""<div class="stats">
<div><b>{coma(met['F1-macro'], 3)}</b><span>F1-macro en prueba (meta 0,90)</span></div>
<div><b>{100 * met['Derivación de etapas 4 y 5']:.0f} %</b><span>etapas 4 y 5 derivadas a tiempo</span></div>
<div><b>{100 * met['Reducción de paneles']:.0f} %</b><span>menos paneles renales</span></div>
<div><b>8</b><span>modelos comparados</span></div>
</div>""")

# ------------------------------------------------------------------ Franja de herramientas
with st.container(key='franja'):
    st.html("""<div class="franja-tit"><div><span>La aplicación</span><h2>Todo el triaje en cuatro herramientas</h2></div>
<p>Para un paciente en consulta o para la agenda completa del día, con la explicación de cada resultado y un control
para saber si el modelo sigue sirviendo.</p></div>""")
    servicios = [
        ('consulta', 'paginas/prediccion.py', 'Predicción en consulta', 'Etapa, probabilidad, acción de triaje y el aporte de cada dato.'),
        ('lote', 'paginas/prediccion_por_lote.py', 'Predicción por lote', 'Un CSV con la agenda; descarga la acción de cada paciente.'),
        ('monitoreo', 'paginas/monitoreo.py', 'Monitoreo', '¿Los pacientes nuevos se parecen a los de entrenamiento? (PSI)'),
        ('modelo', 'paginas/acerca_del_modelo.py', 'Acerca del modelo', 'Datos, variables, coeficientes, métricas y limitaciones.'),
    ]
    for i, (col, (ico, pag, tit, txt)) in enumerate(zip(st.columns(4, gap='medium'), servicios)):
        with col, st.container(key=f'serv{i}'):
            st.html(f'<div class="serv">{icono(ico)}<h4>{tit}</h4><p>{txt}</p></div>')
            st.page_link(pag, label='Abrir', icon=':material/arrow_forward:')

# ------------------------------------------------------------------ Cómo decide
seccion('Cómo decide', 'Cinco datos, un modelo explicable y una acción clara')
variables = ''.join(f"<li>{v['nombre']} ({v['unidad']})</li>" for v in M['variables'])
p1, p2, p3 = st.columns(3, gap='medium')
p1.html(f'<div class="paso"><span class="n">1</span><h4>Datos de bajo costo</h4><ul>{variables}</ul></div>')
p2.html('<div class="paso"><span class="n">2</span><h4>Modelo explicable</h4><p>Regresión logística multinomial: estima la '
        'probabilidad de cada etapa y muestra cuánto aportó cada dato. Se eligió entre 8 modelos comparados con error de '
        'medición simulado.</p></div>')
p3.html(f'<div class="paso"><span class="n">3</span><h4>Zona de duda</h4><p>Si el modelo dice <b>sano</b> con una probabilidad menor '
        f'que {coma(umbral, 2)}, se pide el panel de todos modos. Así, en prueba, ningún paciente con CKD quedó sin panel.</p></div>')
etiquetas = ['Sano', 'Leve o moderada', 'Severa o falla renal']
st.html('<div class="reglas">' + ''.join(
    f'<div class="regla"><span class="d" style="background:{COLOR_ACCION[g]}"></span><div><small>{e}</small><b>{a}</b></div></div>'
    for g, (e, a) in enumerate(zip(etiquetas, M['triaje']['acciones']))) + '</div>')
pie()
