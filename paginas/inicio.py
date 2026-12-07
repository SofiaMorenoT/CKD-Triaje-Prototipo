import pandas as pd
import streamlit as st

from comun import aviso, modelo, pie

M = modelo()
met = M['metricas_prueba_ruido10']

st.title('🩺 Triaje temprano de la Enfermedad Renal Crónica')
st.markdown('**Sistema de soporte a la decisión clínica** que estima la etapa de la enfermedad renal crónica (CKD) con '
            '5 datos de la consulta y del laboratorio básico, *antes* de pedir el panel de función renal, y sugiere la acción de triaje.')
aviso()

st.subheader('Resultados del modelo desplegado en el conjunto de prueba')
st.caption('3.870 pacientes que el modelo no vio, con un error de medición simulado de ±10 %. Métricas recalculadas en la Fase 6.')
c = st.columns(4)
c[0].metric('F1-macro', f"{met['F1-macro']:.3f}".replace('.', ','), help='Promedio del F1 de las 5 etapas; meta de la Fase 1: ≥ 0,90')
c[1].metric('Etapas 4-5 derivadas a nefrología', f"{100 * met['Derivación de etapas 4 y 5']:.1f} %".replace('.', ','), help='Meta: ≥ 90 %')
c[2].metric('Paneles evitados', f"{100 * met['Reducción de paneles']:.1f} %".replace('.', ','), help='Frente a pedir el panel a todos. Meta: ≥ 60 %')
c[3].metric('Pacientes con CKD sin panel', f"{100 * met['CKD clasificados como sanos']:.1f} %".replace('.', ','), help='Máximo permitido: 5 %')

st.subheader('Cómo funciona')
a, b, d = st.columns(3)
with a:
    st.markdown('**1. Cinco datos de bajo costo**')
    st.markdown('\n'.join(f"- {v['nombre']} ({v['unidad']})" for v in M['variables']))
with b:
    st.markdown('**2. Modelo explicable**')
    st.markdown('Regresión logística multinomial: estima la probabilidad de cada etapa y muestra cuánto aportó cada dato. '
                'Se eligió entre 8 modelos comparados en la Fase 4.')
with d:
    st.markdown('**3. Acción de triaje**')
    st.markdown(f"Si el modelo dice *sano* con probabilidad menor que {M['triaje']['umbral_zona_de_duda']:.2f}".replace('.', ',') +
                ', se pide el panel de todos modos (**zona de duda**).')

reglas = pd.DataFrame({'Etapa estimada': ['Sano', 'Leve o moderada', 'Severa o falla renal'],
                       'Acción': M['triaje']['acciones']})
st.dataframe(reglas, hide_index=True, use_container_width=True)

st.subheader('Páginas')
st.page_link('paginas/prediccion.py', label='Predicción en consulta: un paciente, con explicación', icon='🧑‍⚕️')
st.page_link('paginas/prediccion_por_lote.py', label='Predicción por lote: un archivo CSV con la agenda', icon='📋')
st.page_link('paginas/monitoreo.py', label='Monitoreo: ¿los pacientes nuevos se parecen a los de entrenamiento?', icon='📈')
st.page_link('paginas/acerca_del_modelo.py', label='Acerca del modelo: datos, métricas y limitaciones', icon='📄')
pie()
