from pathlib import Path

import pandas as pd
import streamlit as st

import triaje
from comun import aviso, configurar, modelo, pie

configurar('Monitoreo')
M = modelo()
EJ = Path(__file__).resolve().parent.parent / 'ejemplos'
bajo, alto = M['monitoreo']['umbrales_psi']

st.title('📈 Monitoreo del modelo')
st.markdown('Compara un lote de pacientes nuevos con los de entrenamiento. Si la población o la forma de medir cambian, el modelo '
            'puede dejar de funcionar aunque nadie lo note. El indicador es el **PSI** (índice de estabilidad poblacional): '
            f'menor que {bajo:.2f} es estable, entre {bajo:.2f} y {alto:.2f} hay que vigilar y mayor que {alto:.2f} es alerta.'.replace('0.', '0,'))
aviso()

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
    vista = mon.copy()
    vista.loc[vista['Tipo'] == 'Salida del modelo', ['Media de referencia', 'Media del lote']] *= 100
    vista = vista.rename(columns={'Media de referencia': 'Referencia (media o % sin panel)', 'Media del lote': 'Lote (media o % sin panel)'})
    colores = {'Estable': 'background-color:#e9f2fc', 'Vigilar': 'background-color:#fbe3d6', 'Alerta': 'background-color:#eb6834;color:white'}
    st.dataframe(vista.style.format({'Referencia (media o % sin panel)': '{:.1f}', 'Lote (media o % sin panel)': '{:.1f}', 'PSI': '{:.3f}'})
                 .map(lambda e: colores.get(e, ''), subset=['Estado']), hide_index=True, use_container_width=True)
    st.bar_chart(mon.set_index('Indicador')['PSI'], horizontal=True, color='#256abf')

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
