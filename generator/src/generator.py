import hashlib
import math
import uuid
from datetime import timedelta

from config import CITY_TEMPERATURES, CITY_UTC_OFFSETS
from weather import determine_weather_type, get_season


def generate_reading(station, utc_now, seed, sample_index):
    station_id, city, latitude, longitude = station
    local_time = utc_now + timedelta(hours=CITY_UTC_OFFSETS[city])
    low, high = CITY_TEMPERATURES[city][get_season(local_time.month)]
    # A slow weather front shared by stations in the same city.
    phase_key = hashlib.sha256(f"{seed}:{city}".encode()).digest()
    phase = int.from_bytes(phase_key[:4], "big") / 2**32 * math.tau
    front = math.sin(utc_now.timestamp() / (3 * 86400) * math.tau + phase)
    hour = local_time.hour + local_time.minute / 60
    daily = -math.cos((hour - 5) / 24 * math.tau)
    temperature = round((low + high) / 2 + (high - low) * front / 4
                        + 4 * daily + math.sin(station_id) * 0.6, 1)
    humidity = round(max(20, min(100, 72 - 10 * daily + 15 * front)))
    pressure = round(1013 - 10 * front, 1)
    wind_speed = round(5 + 4 * front + math.sin(station_id), 1)

    event_key = f"{seed}:{station_id}:{utc_now.isoformat()}:{sample_index}"
    digest = hashlib.sha256(event_key.encode()).digest()
    is_anomaly = int(int.from_bytes(digest[:2], "big") < 1311)
    anomaly_type = ""
    if is_anomaly:
        kind = digest[2] % 4
        anomaly_type = ("extreme_temperature", "extreme_humidity",
                        "extreme_pressure", "extreme_wind")[kind]
        if kind == 0:
            temperature = round(temperature + 16, 1)
        elif kind == 1:
            humidity = 10
        elif kind == 2:
            pressure = round(pressure - 30, 1)
        else:
            wind_speed = round(wind_speed + 25, 1)

    weather_type = determine_weather_type(humidity, wind_speed)

    return {
        "reading_id": str(uuid.uuid5(uuid.NAMESPACE_URL, event_key)),
        "station_id": station_id,
        "timestamp": utc_now.replace(tzinfo=None),
        "temperature": temperature,
        "humidity": humidity,
        "pressure": pressure,
        "wind_speed": wind_speed,
        "weather_type": weather_type,
        "is_anomaly": is_anomaly,
        "anomaly_type": anomaly_type
    }
