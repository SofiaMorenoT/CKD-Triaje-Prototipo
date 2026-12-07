from pathlib import Path

import altair as alt
import numpy as np
import pandas as pd
import streamlit as st

import triaje
from comun import aviso, configurar, modelo, pie

configurar('Predicción por lote')
M = modelo()
EJ = Path(__file__).resolve().parent.parent / 'ejemplos'

st.title('📋 Predicción por lote')
st.markdown('Cargue un archivo CSV con un paciente por fila y las 5 columnas del modelo (se aceptan los nombres del dataset o en español: '
            '`proteina_orina`, `presion_sistolica`, `presion_diastolica`, `hemoglobina`, `hematocrito`). '
            'Si el archivo trae la columna `etapa_real`, también se calcula el desempeño.')
aviso()

c1, c2, c3 = st.columns([2, 1, 1])
archivo = c1.file_uploader('Archivo CSV', type='csv')
c2.download_button('Descargar plantilla', (EJ / 'plantilla_lote.csv').read_bytes(), 'plantilla_lote.csv', 'text/csv', use_container_width=True)
usar_ejemplo = c3.button('Usar el lote de ejemplo (200 pacientes)', use_container_width=True)
if usar_ejemplo:
    st.session_state['lote'] = 'ejemplo'
if archivo is not None:
    st.session_state['lote'] = 'archivo'

datos = None
if st.session_state.get('lote') == 'archivo' and archivo is not None:
    datos = pd.read_csv(archivo, sep=None, engine='python')
elif st.session_state.get('lote') == 'ejemplo':
    datos = pd.read_csv(EJ / 'lote_ejemplo.csv')

if datos is not None:
    try:
        res = triaje.puntuar(datos, M)
    except ValueError as e:
        st.error(str(e))
        st.stop()
    tabla = pd.concat([datos.reset_index(drop=True), res[['etapa_estimada', 'probabilidad', 'zona_de_duda', 'accion', 'observaciones']].reset_index(drop=True)], axis=1)
    g = res['grupo_triaje'].to_numpy()
    st.subheader(f'Resultado: {len(datos)} pacientes')
    k = st.columns(4)
    k[0].metric('Sin panel', int((g == 0).sum()), f"{100 * np.mean(g == 0):.1f} % de paneles evitados".replace('.', ','), delta_color='off')
    k[1].metric('Panel programado', int((g == 1).sum()), f"{int(res['zona_de_duda'].sum())} por zona de duda", delta_color='off')
    k[2].metric('Derivación prioritaria', int((g == 2).sum()))
    k[3].metric('Datos a revisar', int((g < 0).sum()))

    if 'etapa_real' in datos.columns:
        etapas = [e['nombre'] for e in M['etapas']]
        real = datos['etapa_real'].map({e: i for i, e in enumerate(etapas)}).to_numpy()
        est = res['etapa_estimada'].map({e: i for i, e in enumerate(etapas)}).to_numpy()
        ok = ~np.isnan(real) & ~np.isnan(est)
        real, est, gg = real[ok].astype(int), est[ok].astype(int), g[ok]
        f1 = []
        for e in range(5):
            tp = np.sum((est == e) & (real == e)); fp = np.sum((est == e) & (real != e)); fn = np.sum((est != e) & (real == e))
            f1.append(2 * tp / (2 * tp + fp + fn) if tp + fp + fn else np.nan)
        st.markdown('**Desempeño frente a la etapa real del archivo**')
        d = st.columns(4)
        d[0].metric('F1-macro', f'{np.nanmean(f1):.3f}'.replace('.', ','))
        d[1].metric('Exactitud', f'{100 * np.mean(est == real):.1f} %'.replace('.', ','))
        graves = real >= 3
        d[2].metric('Etapas 4-5 derivadas', f'{100 * np.mean(gg[graves] == 2):.1f} %'.replace('.', ',') if graves.any() else '—')
        enf = real > 0
        d[3].metric('CKD sin panel', f'{100 * np.mean(gg[enf] == 0):.1f} %'.replace('.', ',') if enf.any() else '—')
        cm = pd.crosstab(pd.Categorical([etapas[i] for i in real], categories=etapas),
                         pd.Categorical([etapas[i] for i in est], categories=etapas), dropna=False).stack().reset_index()
        cm.columns = ['Etapa real', 'Etapa estimada', 'Pacientes']
        base = alt.Chart(cm).encode(x=alt.X('Etapa estimada:N', sort=etapas), y=alt.Y('Etapa real:N', sort=etapas))
        mapa = base.mark_rect().encode(color=alt.Color('Pacientes:Q', scale=alt.Scale(scheme='blues'), legend=None))
        txt = base.mark_text(fontSize=12).encode(text='Pacientes:Q', color=alt.condition(alt.datum.Pacientes > cm['Pacientes'].max() / 2, alt.value('white'), alt.value('black')))
        st.altair_chart((mapa + txt).properties(height=260, title='Matriz de confusión'), use_container_width=True)

    st.dataframe(tabla, hide_index=True, use_container_width=True)
    st.download_button('Descargar resultados (CSV)', tabla.to_csv(index=False).encode('utf-8'), 'resultados_triaje.csv', 'text/csv', type='primary')
pie()
