import streamlit as st
import pandas as pd
import numpy as np


st.set_page_config(page_title="Dashboard EP3", layout="wide")

st.title("📊 Dashboard de Observabilidad - Tienda Urbana")
st.markdown("**Estado:** Simulando datos por error de API (Quota Exceeded)")


data = {
    'timestamp': [
        '2024-05-20 10:00:00', '2024-05-20 10:05:00', '2024-05-20 10:15:00', 
        '2024-05-20 10:30:00', '2024-05-20 11:00:00', '2024-05-20 11:10:00'
    ],
    'input': [
        'Hola', '¿Tienen zapatillas?', 'Reclamo pedido #44', 
        'Quiero devolver', 'Stock de poleras', 'Chao'
    ],
    'latency_seconds': [0.5, 2.3, 4.1, 1.8, 2.0, 0.2],
    'tool_used': [
        'General', 'RAG (Consulta)', 'Escritura (Email)', 
        'RAG (Consulta)', 'RAG (Consulta)', 'General'
    ],
    'error_flag': [0, 0, 0, 0, 0, 0]
}

df = pd.DataFrame(data)


col1, col2, col3 = st.columns(3)
col1.metric("Total Interacciones", len(df))
col2.metric("Latencia Promedio", f"{df['latency_seconds'].mean():.2f} s")
col3.metric("Tasa de Errores", "0%")

st.divider()


c1, c2 = st.columns(2)

with c1:
    st.subheader("⏱️ Latencia (Velocidad)")
    st.line_chart(df.set_index('timestamp')['latency_seconds'])

with c2:
    st.subheader("🛠️ Uso de Herramientas")
    st.bar_chart(df['tool_used'].value_counts())

st.divider()


st.subheader("📝 Registro de Logs (Censurados)")
st.dataframe(df)