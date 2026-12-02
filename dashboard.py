import streamlit as st
import pandas as pd
import mysql.connector

st.title("🌫️ Contaminación del Aire en Tijuana (2025)")
st.write("Análisis de calidad del aire en 4 zonas de Tijuana a partir de nuestra base de datos MySQL.")

conexion = mysql.connector.connect(
    host="127.0.0.1",
    user="root",
    password="1234",
    database="contaminacion_tijuana",
    port=3306
)

query = """
    SELECT 
        m.fecha_hora,
        z.nombre_zona,
        n.categoria AS nivel_riesgo,
        m.pm10,
        m.pm2_5,
        m.velocidad_viento_kmh
    FROM mediciones_contaminacion m
    INNER JOIN zonas_monitoreo z ON m.id_zona = z.id_zona
    INNER JOIN niveles_riesgo n ON m.id_nivel = n.id_nivel
"""
df = pd.read_sql(query, conexion)
conexion.close()

df["mes"] = pd.to_datetime(df["fecha_hora"]).dt.month

st.header("1. Promedio de Contaminación por Mes (2025)")
st.write("Muestra en qué meses suben más las partículas PM2.5 y PM10:")

datos_mes = df.groupby("mes")[["pm2_5", "pm10"]].mean()
st.line_chart(datos_mes)

st.header("2. Contaminación Promedio por Zona de Tijuana")
st.write("Compara qué zona tiene peor calidad del aire:")

datos_zona = df.groupby("nombre_zona")[["pm2_5", "pm10"]].mean()
st.bar_chart(datos_zona)

st.header("3. Cantidad de Horas por Nivel de Riesgo")
st.write("Clasificación según la norma oficial de salud (Buena, Aceptable, Mala):")

datos_riesgo = df["nivel_riesgo"].value_counts()
st.bar_chart(datos_riesgo)