"""Punto de entrada de la aplicación de triaje de CKD (Streamlit)."""
import streamlit as st

from comun import estilo

st.set_page_config(page_title='Triaje CKD', page_icon='🩺', layout='wide')
estilo()
pagina = st.navigation([
    st.Page('paginas/inicio.py', title='Inicio', icon='🩺', default=True),
    st.Page('paginas/prediccion.py', title='Predicción en consulta', icon='🧑‍⚕️'),
    st.Page('paginas/prediccion_por_lote.py', title='Predicción por lote', icon='📋'),
    st.Page('paginas/monitoreo.py', title='Monitoreo', icon='📈'),
    st.Page('paginas/acerca_del_modelo.py', title='Acerca del modelo', icon='📄'),
])
pagina.run()
