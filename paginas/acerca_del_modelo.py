import pandas as pd
import streamlit as st

from comun import REPOSITORIO, configurar, encabezado, modelo, pie, seccion

configurar('Acerca del modelo')
M = modelo()

encabezado('Ficha técnica', 'Acerca del modelo',
           'Qué datos usa, cómo se eligió, cuánto acierta y cuáles son sus límites. Todo el proceso está documentado en las 6 fases de CRISP-DM.')
c1, c2 = st.columns([1.2, 1])
with c1:
    seccion('Modelo', 'Ficha del modelo')
    st.markdown(f"""
- **Versión:** {M['version']} ({M['fecha']})
- **Algoritmo:** {M['algoritmo']}
- **Datos de entrenamiento:** {format(M['entrenamiento']['pacientes'], ',').replace(',', '.')} pacientes del dataset *Chronic Kidney Disease* (Kaggle, sintético), conjunto de entrenamiento de la Fase 3
- **Objetivo:** estimar la etapa de CKD sin el panel de función renal (creatinina, BUN y TFGe), que se excluyó para evitar fuga de información
- **Selección:** 8 modelos comparados con validación cruzada medida con ruido de ±10 % (Fase 4); se eligió el modelo interpretable a menos de 0,01 del mejor
- **Código, datos y notebooks de las 6 fases:** [{REPOSITORIO.split('/')[-1]}]({REPOSITORIO})
""")
    seccion('Entradas', 'Variables')
    st.dataframe(pd.DataFrame([{'Variable': v['nombre'], 'Unidad': v['unidad'], 'Rango en entrenamiento': f"{v['rango_entrenamiento'][0]:g} a {v['rango_entrenamiento'][1]:g}",
                                'Variable con alerta': 'Sí' if v['con_alerta'] else 'No'} for v in M['variables']]), hide_index=True, width='stretch')
    seccion('Explicabilidad', 'Coeficientes (variables estandarizadas)')
    coef = pd.DataFrame(M['coeficientes'], index=[e['nombre'] for e in M['etapas']], columns=[v['nombre'] for v in M['variables']]).T.round(2)
    st.dataframe(coef, width='stretch')
    st.caption('Un coeficiente positivo aumenta la probabilidad de esa etapa cuando la variable sube.')
with c2:
    seccion('Evaluación', 'Desempeño en prueba con ±10 % de ruido')
    st.caption('Modelo desplegado, recalculado en la Fase 6 con los 3.870 pacientes de prueba.')
    met = M['metricas_prueba_ruido10']
    metas = {'F1-macro': '≥ 0,90', 'Sensibilidad etapa 4': '≥ 0,90', 'Sensibilidad etapa 5': '≥ 0,90', 'CKD clasificados como sanos': '≤ 0,05',
             'Derivación de etapas 4 y 5': '≥ 0,90', 'Reducción de paneles': '≥ 0,60'}
    st.dataframe(pd.DataFrame([{'Métrica': k, 'Valor': f'{v:.4f}'.replace('.', ','), 'Meta (Fase 1)': metas.get(k, '—')} for k, v in met.items()]),
                 hide_index=True, width='stretch')
    seccion('Uso responsable', 'Limitaciones')
    for lim in M['limitaciones']:
        st.markdown(f'- {lim}')
    seccion('Clases', 'Etapas')
    st.dataframe(pd.DataFrame(M['etapas'])[['nombre', 'descripcion']].rename(columns={'nombre': 'Etapa', 'descripcion': 'Descripción'}),
                 hide_index=True, width='stretch')
pie()
