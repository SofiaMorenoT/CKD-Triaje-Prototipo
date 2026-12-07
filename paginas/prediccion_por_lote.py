from pathlib import Path

import altair as alt
import numpy as np
import pandas as pd
import streamlit as st

import triaje
from comun import configurar, encabezado, modelo, pie, seccion

configurar('Predicción por lote')
M = modelo()
EJ = Path(__file__).resolve().parent.parent / 'ejemplos'

encabezado('La agenda del día', 'Predicción por lote',
           'Cargue un archivo CSV con un paciente por fila y las 5 columnas del modelo (nombres del dataset o en español: '
           '<code>proteina_orina</code>, <code>presion_sistolica</code>, <code>presion_diastolica</code>, <code>hemoglobina</code>, '
           '<code>hematocrito</code>). Si trae la columna <code>etapa_real</code>, también se calcula el desempeño.')

c1, c2, c3 = st.columns([1.7, 1, 1.25], vertical_alignment='center')
archivo = c1.file_uploader('Archivo CSV', type='csv')
c2.download_button('Descargar plantilla', (EJ / 'plantilla_lote.csv').read_bytes(), 'plantilla_lote.csv', 'text/csv', width='stretch')
usar_ejemplo = c3.button('Usar el lote de ejemplo', icon=':material/group:', width='stretch', type='primary',
                         help='200 pacientes de prueba con su etapa real')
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
    seccion('Resultado', f'{len(datos)} pacientes clasificados')
    k = st.columns(4)
    k[0].metric('Sin panel', int((g == 0).sum()), f"{100 * np.mean(g == 0):.1f} % evitados".replace('.', ','), delta_color='off', delta_arrow='off')
    k[1].metric('Panel programado', int((g == 1).sum()), f"{int(res['zona_de_duda'].sum())} por zona de duda", delta_color='off', delta_arrow='off')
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
        seccion('Desempeño', 'Frente a la etapa real del archivo')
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
        base = alt.Chart(cm).encode(x=alt.X('Etapa estimada:N', sort=etapas, axis=alt.Axis(labelAngle=0, orient='top')),
                                    y=alt.Y('Etapa real:N', sort=etapas, axis=alt.Axis(labelLimit=200)))
        mapa = base.mark_rect(stroke='white', strokeWidth=2).encode(
            color=alt.Color('Pacientes:Q', scale=alt.Scale(type='sqrt', range=['#f2f9fa', '#0b8396']), legend=None))
        txt = base.mark_text(fontSize=13).encode(text='Pacientes:Q', color=alt.condition(alt.datum.Pacientes > cm['Pacientes'].max() / 4, alt.value('white'), alt.value('#23304a')))
        st.altair_chart((mapa + txt).properties(height=300, title='Matriz de confusión'), width='stretch')

    st.dataframe(tabla, hide_index=True, width='stretch')
    st.download_button('Descargar resultados (CSV)', tabla.to_csv(index=False).encode('utf-8'), 'resultados_triaje.csv', 'text/csv', type='primary')
pie()
