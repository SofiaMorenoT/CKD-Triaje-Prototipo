from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st

import triaje
from comun import TURQUESA, configurar, encabezado, modelo, pie, seccion

configurar('Monitoreo')
M = modelo()
EJ = Path(__file__).resolve().parent.parent / 'ejemplos'
bajo, alto = M['monitoreo']['umbrales_psi']

encabezado('Mantenimiento', 'Monitoreo del modelo',
           ('Compara un lote de pacientes nuevos con los de entrenamiento. Si la población o la forma de medir cambian, el modelo '
            'puede dejar de funcionar aunque nadie lo note. El indicador es el <b>PSI</b> (índice de estabilidad poblacional): '
            f'menor que {bajo:.2f} es estable, entre {bajo:.2f} y {alto:.2f} hay que vigilar y mayor que {alto:.2f} es alerta.').replace('0.', '0,'))

opcion = st.radio('Lote a revisar', ['Lote de ejemplo (misma población que el entrenamiento)',
                                      'Lote con deriva (más pacientes con CKD y mediciones con ±20 % de error)',
                                      'Mi propio archivo CSV'], horizontal=False)
datos = None
if opcion.startswith('Lote de ejemplo'):
    datos = pd.read_csv(EJ / 'lote_ejemplo.csv')
elif opcion.startswith('Lote con deriva'):
    datos = pd.read_csv(EJ / 'lote_con_deriva.csv')
else:
    archivo = st.file_uploader('Archivo CSV con las 5 columnas del modelo', type='csv')
    if archivo is not None:
        datos = pd.read_csv(archivo, sep=None, engine='python')

if datos is not None:
    try:
        mon = triaje.monitorear(datos, M)
    except ValueError as e:
        st.error(str(e))
        st.stop()
    estado = max(mon['Estado'], key=triaje.ESTADOS_PSI.index)
    msg = {'Estable': ('success', 'Los pacientes del lote se parecen a los de entrenamiento: el modelo se puede seguir usando.'),
           'Vigilar': ('warning', 'Hay cambios moderados: revise cómo se están tomando las mediciones y repita el control el próximo mes.'),
           'Alerta': ('error', 'Los pacientes del lote son distintos a los de entrenamiento: audite los datos y evalúe el modelo con '
                               'etapas confirmadas antes de seguir usándolo (plan de mantenimiento).')}[estado]
    getattr(st, msg[0])(f'**Estado general: {estado}.** {msg[1]}')
    seccion('Indicadores', 'PSI de cada variable y de las acciones de triaje')
    vista = mon.copy()
    vista.loc[vista['Tipo'] == 'Salida del modelo', ['Media de referencia', 'Media del lote']] *= 100
    vista = vista.rename(columns={'Media de referencia': 'Referencia (media o % sin panel)', 'Media del lote': 'Lote (media o % sin panel)'})
    colores = {'Estable': 'background-color:#dff3f6;color:#0b6f80', 'Vigilar': 'background-color:#fdebd8;color:#9a5212', 'Alerta': 'background-color:#d64b3b;color:white'}
    st.dataframe(vista.style.format({'Referencia (media o % sin panel)': '{:.1f}', 'Lote (media o % sin panel)': '{:.1f}', 'PSI': '{:.3f}'})
                 .map(lambda e: colores.get(e, ''), subset=['Estado']), hide_index=True, width='stretch')
    col_estado = {'Estable': TURQUESA, 'Vigilar': '#e08a1e', 'Alerta': '#d64b3b'}
    barras = alt.Chart(mon).mark_bar(cornerRadiusEnd=4, size=20).encode(
        x=alt.X('PSI:Q', title='PSI frente a entrenamiento'),
        y=alt.Y('Indicador:N', sort=list(mon['Indicador']), title=None, axis=alt.Axis(labelLimit=260, labelFontSize=12)),
        color=alt.Color('Estado:N', scale=alt.Scale(domain=list(col_estado), range=list(col_estado.values())),
                        legend=alt.Legend(orient='top', title=None)),
        tooltip=['Indicador', alt.Tooltip('PSI:Q', format='.3f'), 'Estado'])
    umbrales = alt.Chart(pd.DataFrame({'u': [bajo, alto]})).mark_rule(strokeDash=[5, 4], color='#5b6b80').encode(x='u:Q')
    st.altair_chart((barras + umbrales).properties(height=250), width='stretch')
    st.caption(f'Líneas punteadas: umbrales de {bajo:.2f} (vigilar) y {alto:.2f} (alerta).'.replace('0.', '0,'))

with st.expander('Plan de mantenimiento'):
    st.markdown(f"""
| Frecuencia | Indicador | Umbral | Acción |
|---|---|---|---|
| Cada lote | Valores imposibles o faltantes | Fuera del rango plausible | No se clasifica al paciente; se pide revisar el dato |
| Mensual | PSI de las 5 variables y de las acciones | {bajo:.2f} vigilar · {alto:.2f} alerta | Revisar tomas y unidades; si hay alerta, evaluar con etiquetas |
| Mensual | % de pacientes sin panel | Fuera de 70 % a 78 % | Revisar cambios en la población atendida |
| Trimestral | Sensibilidad etapas 4-5 y CKD sin panel (panel a un 5 % aleatorio de los sanos) | < 0,90 o > 5 % | Reentrenar con datos nuevos etiquetados |
| Anual | Revisión con nefrología | Cambio de guías, equipos o laboratorio | Repetir las Fases 3 a 5 y publicar una nueva versión |
""".replace('0.', '0,'))
pie()
