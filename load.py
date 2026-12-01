import pandas as pd
import mysql.connector
from mysql.connector import Error
from extract import extraer_todas_las_zonas

def clasificar_riesgo_pm25(pm25):
    if pd.isna(pm25) or pm25 <= 15.00:
        return 1  # Buena
    elif pm25 <= 33.00:
        return 2  # Aceptable
    elif pm25 <= 79.00:
        return 3  # Mala
    return 4  # Muy Mala

def transformar_datos(df):
    df_limpio = df.copy()
    df_limpio["fecha_hora"] = pd.to_datetime(df_limpio["time"]).dt.strftime("%Y-%m-%d %H:%M:%S")
    df_limpio["id_nivel"] = df_limpio["pm2_5"].apply(clasificar_riesgo_pm25)

    return df_limpio.where(pd.notnull(df_limpio), None)

class BaseDatosContaminacion:
    def __init__(self, host="127.0.0.1", user="root", password="1234", database="contaminacion_tijuana", port=3306):
        self.config = {
            "host": host,
            "user": user,
            "password": password,
            "database": database,
            "port": port
        }
        self.conexion = None

    def conectar(self):
        self.conexion = mysql.connector.connect(**self.config)

    def cerrar(self):
        if self.conexion and self.conexion.is_connected():
            self.conexion.close()

    def insertar_mediciones(self, df):
        self.conectar()
        cursor = self.conexion.cursor()

        query = """
            INSERT IGNORE INTO mediciones_contaminacion 
            (id_zona, id_nivel, fecha_hora, pm10, pm2_5, monoxido_carbono, 
             dioxido_nitrogeno, ozono, temperatura_c, velocidad_viento_kmh)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """

        registros = [
            (
                int(fila["id_zona"]),
                int(fila["id_nivel"]),
                fila["fecha_hora"],
                fila["pm10"],
                fila["pm2_5"],
                fila["carbon_monoxide"],
                fila["nitrogen_dioxide"],
                fila["ozone"],
                fila["temperature_2m"],
                fila["wind_speed_10m"]
            )
            for _, fila in df.iterrows()
        ]

        cursor.executemany(query, registros)
        self.conexion.commit()
        insertados = cursor.rowcount
        cursor.close()
        self.cerrar()
        return insertados

    def obtener_total_registros(self):
        self.conectar()
        cursor = self.conexion.cursor()
        cursor.execute("SELECT COUNT(*) FROM mediciones_contaminacion;")
        total = cursor.fetchone()[0]
        cursor.close()
        self.cerrar()
        return total

if __name__ == "__main__":
    try:
        print("1. Ejecutando extracción...")
        df_crudo = extraer_todas_las_zonas()

        print("2. Transformando y normalizando datos...")
        df_listo = transformar_datos(df_crudo)

        print("3. Guardando en MySQL...")
        # Aquí es donde se manda realmente la contraseña:
        db = BaseDatosContaminacion(
            host="127.0.0.1",
            user="root",
            password="1234",
            database="contaminacion_tijuana"
        )
        nuevos = db.insertar_mediciones(df_listo)
        total = db.obtener_total_registros()

        print(f"Proceso completado: {nuevos} registros nuevos insertados.")
        print(f"Total de registros en la base de datos: {total}")

    except Error as e:
        print(f"Error al conectar o insertar en MySQL: {e}")