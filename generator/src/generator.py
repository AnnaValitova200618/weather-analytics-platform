
<<<<<<< HEAD
import os
import hashlib
=======
>>>>>>> 9d19eba2875a552bafe5afc50d631a9b0f668bd9
import uuid

from datetime import datetime, timezone, timedelta

<<<<<<< HEAD
import clickhouse_connect
from dotenv import load_dotenv


load_dotenv()

READING_COLUMNS = [
    "reading_id",
    "station_id",
    "timestamp",
    "temperature",
    "humidity",
    "pressure",
    "wind_speed",
    "weather_type",
    "is_anomaly",
    "anomaly_type"
]

# Часовые пояса городов относительно UTC.
CITY_UTC_OFFSETS = {
    "Vladivostok": 10,
    "Moscow": 3,
    "Saint Petersburg": 3,
    "Novosibirsk": 7,
    "Sochi": 3
}


# Примерные диапазоны температуры по сезонам.
CITY_TEMPERATURES = {
    "Vladivostok": {
        "winter": (-15, -5),
        "spring": (1, 12),
        "summer": (18, 26),
        "autumn": (3, 14)
    },
    "Moscow": {
        "winter": (-12, -3),
        "spring": (3, 14),
        "summer": (18, 27),
        "autumn": (2, 13)
    },
    "Saint Petersburg": {
        "winter": (-10, -2),
        "spring": (2, 12),
        "summer": (16, 24),
        "autumn": (3, 12)
    },
    "Novosibirsk": {
        "winter": (-25, -12),
        "spring": (0, 13),
        "summer": (18, 28),
        "autumn": (-2, 11)
    },
    "Sochi": {
        "winter": (3, 12),
        "spring": (10, 20),
        "summer": (22, 30),
        "autumn": (12, 22)
    }
}


def get_clickhouse_client():
    return clickhouse_connect.get_client(
        host=os.getenv("CLICKHOUSE_HOST", "localhost"),
        port=int(os.getenv("CLICKHOUSE_PORT", 8123)),
        username=os.getenv("CLICKHOUSE_USER"),
        password=os.getenv("CLICKHOUSE_PASSWORD"),
        database=os.getenv("CLICKHOUSE_DATABASE", "weather")
    )

def prepare_batch(readings):
    return [
        [reading[column] for column in READING_COLUMNS]
        for reading in readings
    ]

def insert_batch_with_retry(client, batch):
    retry_attempts = int(os.getenv("GENERATOR_RETRY_ATTEMPTS", 5))
    retry_delay = int(os.getenv("GENERATOR_RETRY_DELAY", 2))

    for attempt in range(1, retry_attempts + 1):
        try:
            if client is None:
                client = get_clickhouse_client()
                client.query("SELECT 1")
            client.insert(
                "weather_readings",
                batch,
                column_names=READING_COLUMNS
            )
            return client
        except Exception as error:
            print(f"Ошибка записи: {error}")
            if client is not None:
                try:
                    client.close()
                except Exception:
                    pass
            client = None
            if attempt == retry_attempts:
                raise
            delay = retry_delay * (2 ** (attempt - 1))
            print(
                f"Попытка {attempt}/{retry_attempts} не удалась. "
                f"Повтор через {delay} сек."
            )
            time.sleep(delay)
    return client

def get_stations(client):
    result = client.query(
        "SELECT station_id, city, latitude, longitude "
        "FROM stations ORDER BY station_id"
    )
    return result.result_rows


def get_season(month):
    if month in (12, 1, 2):
        return "winter"
    if month in (3, 4, 5):
        return "spring"
    if month in (6, 7, 8):
        return "summer"
    return "autumn"


def determine_weather_type(humidity, wind_speed):
    if wind_speed >= 15:
        return "Windy"

    if humidity >= 85:
        return "Rainy"

    if humidity >= 65:
        return "Cloudy"

    return "Clear"


def generate_reading(station, utc_now, seed, sample_index):
=======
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

>>>>>>> 9d19eba2875a552bafe5afc50d631a9b0f668bd9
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

<<<<<<< HEAD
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
=======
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
>>>>>>> 9d19eba2875a552bafe5afc50d631a9b0f668bd9

    # Определение типа погоды.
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
<<<<<<< HEAD


def main():
    interval = int(os.getenv("GENERATOR_INTERVAL", 10))
    batch_size = int(os.getenv("GENERATOR_BATCH_SIZE", 10))

    client = None

    print("Запуск генератора погоды...")
    print(f"Интервал: {interval} сек.")
    print(f"Размер пакета: {batch_size}")
    print("Для остановки нажмите Ctrl+C.\n")

    try:
        client = get_clickhouse_client()
        stations = get_stations(client)

        if not stations:
            raise RuntimeError("В ClickHouse нет метеостанций!")

        print(f"Загружено метеостанций: {len(stations)}\n")

        seed = int(os.getenv('GENERATOR_SEED') or 42)
        batch_number = 0
        while True:
            batch_time = datetime.now(timezone.utc).replace(microsecond=0)
            readings = []

            for index in range(batch_size):
                station = stations[(seed + batch_number * batch_size + index) % len(stations)]
                reading = generate_reading(station, batch_time, seed, index)
                readings.append(reading)

            batch = prepare_batch(readings)
            client = insert_batch_with_retry(client, batch)
            anomalies = sum(
                reading["is_anomaly"] for reading in readings
            )

            print(
                f"Записано показаний: {len(batch)} | "
                f"Аномалий: {anomalies}"
            )

            batch_number += 1
            time.sleep(interval)

    except KeyboardInterrupt:
        print("\nПолучен сигнал остановки генератора.")

    finally:
        if client is not None:
            client.close()

        print("Генератор остановлен.")


if __name__ == "__main__":
    main()
=======
>>>>>>> 9d19eba2875a552bafe5afc50d631a9b0f668bd9
