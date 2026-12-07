import altair as alt
import pandas as pd
import streamlit as st

import triaje
from comun import NARANJA, TURQUESA, TURQUESA_CLARO, configurar, encabezado, modelo, pie, seccion, tarjeta_accion

configurar('Predicción')
M = modelo()
V = M['variables']
EJEMPLOS = {
    'Paciente sano': [3, 108, 70, 14.5, 44],
    'CKD leve': [30, 128, 84, 12, 40],
    'CKD moderada': [95, 142, 95, 10, 34],
    'CKD severa': [220, 160, 105, 8, 28],
    'Falla renal': [400, 175, 112, 6, 24],
    'Caso dudoso (límite sano-leve)': [7, 118, 78, 13, 41]}

encabezado('Un paciente', 'Predicción en consulta',
           'Ingrese los 5 datos del paciente. El modelo estima la etapa de CKD y la acción de triaje, y explica qué datos pesaron más.')

ejemplo = st.selectbox('Cargar un ejemplo (opcional)', ['—'] + list(EJEMPLOS))
if ejemplo != '—' and st.session_state.get('ejemplo_cargado') != ejemplo:
    for v, valor in zip(V, EJEMPLOS[ejemplo]):
        st.session_state[v['columna']] = float(valor)
    st.session_state['ejemplo_cargado'] = ejemplo

with st.form('paciente'):
    cols = st.columns(5)
    valores = {}
    for col, v in zip(cols, V):
        lo, hi = v['rango_plausible']
        valores[v['columna']] = col.number_input(f"{v['nombre']} ({v['unidad']})", min_value=float(lo), max_value=float(hi),
                                                 value=float(st.session_state.get(v['columna'], v['mediana'])),
                                                 step=1.0 if v['escala'] > 3 else 0.1, key=v['columna'],
                                                 help=f"{v['descripcion']}. Rango en entrenamiento: {v['rango_entrenamiento'][0]:g} a {v['rango_entrenamiento'][1]:g}")
    enviado = st.form_submit_button('Estimar etapa', type='primary', width='stretch')

if enviado:
    r = triaje.puntuar(pd.DataFrame([valores]), M).iloc[0]
    etapas = [e['nombre'] for e in M['etapas']]
    desc = {e['nombre']: e['descripcion'] for e in M['etapas']}
    izq, der = st.columns([1, 1.25])
    with izq:
        st.metric('Etapa estimada', r['etapa_estimada'], help=desc.get(r['etapa_estimada'], ''))
        st.caption(desc.get(r['etapa_estimada'], ''))
        detalle = f"Probabilidad de la etapa estimada: {100 * r['probabilidad']:.1f} %".replace('.', ',')
        if r['zona_de_duda']:
            detalle += (f". El modelo dice «sano», pero con menos de {100 * M['triaje']['umbral_zona_de_duda']:.0f} % de probabilidad: "
                        'por seguridad se pide el panel programado (zona de duda).')
        tarjeta_accion(r['grupo_triaje'], r['accion'], detalle)
        if r['observaciones']:
            st.warning(r['observaciones'])
    with der:
        probs = pd.DataFrame({'Etapa': etapas, 'Probabilidad': [r[f'prob_{triaje._normalizar(e)}'] for e in etapas]})
        graf = alt.Chart(probs).mark_bar(cornerRadiusEnd=3).encode(
            x=alt.X('Probabilidad:Q', scale=alt.Scale(domain=[0, 1]), axis=alt.Axis(format='%')),
            y=alt.Y('Etapa:N', sort=etapas, title=None, axis=alt.Axis(labelLimit=200, labelFontSize=13)),
            color=alt.condition(alt.datum.Etapa == r['etapa_estimada'], alt.value(TURQUESA), alt.value(TURQUESA_CLARO)),
            tooltip=['Etapa', alt.Tooltip('Probabilidad:Q', format='.1%')]).properties(height=250, title='Probabilidad de cada etapa')
        st.altair_chart(graf, width='stretch')

    if r['grupo_triaje'] >= 0:
        seccion('Explicación', '¿Por qué esta etapa?')
        ex = triaje.explicar(valores, M)
        ex['Sentido'] = ex['Aporte'].apply(lambda a: f"a favor de «{r['etapa_estimada']}»" if a > 0 else f"en contra de «{r['etapa_estimada']}»")
        g = alt.Chart(ex).mark_bar(cornerRadiusEnd=3).encode(
            x=alt.X('Aporte:Q', title=f"Aporte al puntaje de «{r['etapa_estimada']}»"),
            y=alt.Y('Variable:N', sort=list(ex['Variable']), title=None),
            color=alt.condition(alt.datum.Aporte > 0, alt.value(TURQUESA), alt.value(NARANJA)),
            tooltip=['Variable', 'Valor', 'Unidad', 'Aporte']).properties(height=200)
        a1, a2 = st.columns([1.3, 1])
        a1.altair_chart(g, width='stretch')
        a2.dataframe(ex[['Variable', 'Valor', 'Unidad', 'Aporte']], hide_index=True, width='stretch')
        a2.caption('Aporte = coeficiente del modelo × valor estandarizado. Barras turquesa: empujan hacia la etapa estimada; '
                   'naranjas: la alejan.')
pie()
