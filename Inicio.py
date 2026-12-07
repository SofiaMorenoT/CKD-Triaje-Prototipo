"""Punto de entrada de la aplicación de triaje de CKD (Streamlit)."""
import streamlit as st

from comun import estilo

st.set_page_config(page_title='Triaje CKD', page_icon=':material/nephrology:', layout='wide')
estilo()
pagina = st.navigation([
    st.Page('paginas/inicio.py', title='Inicio', icon=':material/home:', default=True),
    st.Page('paginas/prediccion.py', title='Predicción en consulta', icon=':material/stethoscope:'),
    st.Page('paginas/prediccion_por_lote.py', title='Predicción por lote', icon=':material/upload_file:'),
    st.Page('paginas/monitoreo.py', title='Monitoreo', icon=':material/monitoring:'),
    st.Page('paginas/acerca_del_modelo.py', title='Acerca del modelo', icon=':material/description:'),
])
pagina.run()
