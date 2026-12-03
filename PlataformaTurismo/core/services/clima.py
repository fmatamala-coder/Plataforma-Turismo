from datetime import date, timedelta
import requests

CONDICIONES_CLIMA = {
    0: "☀️ Despejado",
    1: "🌤️ Mayormente despejado",
    2: "⛅ Parcialmente nublado",
    3: "☁️ Nublado",
    45: "🌫️ Niebla",
    48: "🌫️ Niebla con escarcha",
    51: "🌦️ Llovizna ligera",
    61: "🌧️ Lluvia ligera",
    63: "🌧️ Lluvia moderada",
    65: "🌧️ Lluvia intensa",
    71: "❄️ Nieve ligera",
    73: "❄️ Nieve moderada",
    80: "🌦️ Chubascos",
    95: "⛈️ Tormenta eléctrica",
}


def obtener_clima(latitud, longitud, fecha):
    hoy = date.today()
    limite = hoy + timedelta(days=14)

    # Regla: No consultar ni mostrar pronósticos fuera de los próximos 14 días
    if not (hoy <= fecha <= limite):
        return None

    url = "https://api.open-meteo.com/v1/forecast"
    params = {
        "latitude": float(latitud),
        "longitude": float(longitud),
        "daily": "weathercode,temperature_2m_max,temperature_2m_min",
        "timezone": "America/Santiago",
        "forecast_days": 16,
    }

    try:
        respuesta = requests.get(url, params=params, timeout=3)
        respuesta.raise_for_status()
        datos = respuesta.json().get("daily", {})

        fecha_str = fecha.isoformat()
        fechas_disponibles = datos.get("time", [])

        # Si no hay información para esa fecha exacta
        if fecha_str not in fechas_disponibles:
            return None

        indice = fechas_disponibles.index(fecha_str)
        codigo = datos["weathercode"][indice]

        return {
            "min": round(datos["temperature_2m_min"][indice]),
            "max": round(datos["temperature_2m_max"][indice]),
            "condicion": CONDICIONES_CLIMA.get(codigo, "🌡️ Variable"),
        }
    except Exception:
        # Gestiona caídas de la API o falta de conexión sin romper la aplicación
        return None
