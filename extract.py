import requests
import pandas as pd

ZONAS_TIJUANA = [
    {"id_zona": 1, "nombre": "Mesa de Otay", "lat": 32.5335, "lon": -116.9355},
    {"id_zona": 2, "nombre": "Zona Rio", "lat": 32.5283, "lon": -117.0189},
    {"id_zona": 3, "nombre": "Playas de Tijuana", "lat": 32.5210, "lon": -117.1235},
    {"id_zona": 4, "nombre": "La Presa / El Florido", "lat": 32.4731, "lon": -116.8687},
]

def extraer_datos_zona(zona, anio=2025, dia_del_mes=1):
    fecha_inicio = f"{anio}-01-01"
    fecha_fin = f"{anio}-12-31"

    url_aire = "https://air-quality-api.open-meteo.com/v1/air-quality"
    params_aire = {
        "latitude": zona["lat"],
        "longitude": zona["lon"],
        "hourly": ["pm10", "pm2_5", "carbon_monoxide", "nitrogen_dioxide", "ozone"],
        "start_date": fecha_inicio,
        "end_date": fecha_fin,
        "timezone": "America/Tijuana",
    }
    resp_aire = requests.get(url_aire, params=params_aire, timeout=20)
    resp_aire.raise_for_status()
    df_aire = pd.DataFrame(resp_aire.json()["hourly"])

    url_clima = "https://archive-api.open-meteo.com/v1/archive"
    params_clima = {
        "latitude": zona["lat"],
        "longitude": zona["lon"],
        "hourly": ["temperature_2m", "wind_speed_10m"],
        "start_date": fecha_inicio,
        "end_date": fecha_fin,
        "timezone": "America/Tijuana",
    }
    resp_clima = requests.get(url_clima, params=params_clima, timeout=20)
    resp_clima.raise_for_status()
    df_clima = pd.DataFrame(resp_clima.json()["hourly"])

    df_completo = pd.merge(df_aire, df_clima, on="time")
    fechas = pd.to_datetime(df_completo["time"])
    df_filtrado = df_completo[fechas.dt.day == dia_del_mes].copy()

    df_filtrado["id_zona"] = zona["id_zona"]
    df_filtrado["nombre_zona"] = zona["nombre"]

    return df_filtrado

def extraer_todas_las_zonas():
    lista_dataframes = []

    for zona in ZONAS_TIJUANA:
        print(f"Extrayendo datos de {zona['nombre']}...")
        df_zona = extraer_datos_zona(zona)
        lista_dataframes.append(df_zona)

    df_total = pd.concat(lista_dataframes, ignore_index=True)
    return df_total

if __name__ == "__main__":
    datos = extraer_todas_las_zonas()
    print(f"\nExtracción exitosa. Total de registros obtenidos: {len(datos)}")
    print(datos.head())
    datos.to_csv("datos_tijuana_2025.csv", index=False)