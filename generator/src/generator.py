
import uuid

from datetime import datetime, timezone, timedelta

from config import CITY_UTC_OFFSETS
from weather import (
    generate_temperature,
    generate_humidity,
    generate_pressure,
    generate_wind_speed,
    determine_weather_type
)
from anomalies import generate_anomaly


def generate_reading(station):
    """Создаёт одно погодное наблюдение для метеостанции."""

    station_id, city, latitude, longitude = station

    utc_now = datetime.now(timezone.utc)

    utc_offset = CITY_UTC_OFFSETS[city]
    local_time = utc_now + timedelta(hours=utc_offset)

    # Генерация основных погодных показателей.
    temperature = generate_temperature(city, local_time)
    humidity = generate_humidity(temperature)
    pressure = generate_pressure()
    wind_speed = generate_wind_speed()

    # Проверка и внесение аномалии.
    (
        temperature,
        humidity,
        pressure,
        wind_speed,
        is_anomaly,
        anomaly_type
    ) = generate_anomaly(
        temperature,
        humidity,
        pressure,
        wind_speed
    )

    # Определение типа погоды.
    weather_type = determine_weather_type(humidity, wind_speed)

    return {
        "reading_id": str(uuid.uuid4()),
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
