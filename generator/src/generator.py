
import os
import random
import uuid
import math
import time
from datetime import datetime, timezone, timedelta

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


def choose_station(stations):
    return random.choice(stations)


def get_season(month):
    if month in (12, 1, 2):
        return "winter"
    if month in (3, 4, 5):
        return "spring"
    if month in (6, 7, 8):
        return "summer"
    return "autumn"


def generate_temperature(city, local_time):
    season = get_season(local_time.month)

    min_temp, max_temp = CITY_TEMPERATURES[city][season]

    # Суточное колебание: ночью прохладнее, днём теплее.
    daily_change = -4 * math.cos(
        2 * math.pi * (local_time.hour - 5) / 24
    )

    temperature = random.uniform(min_temp, max_temp) + daily_change

    return round(temperature, 1)


def generate_humidity(temperature):
    # При повышении температуры типичная относительная влажность
    base_humidity = 75 - (temperature - 10) * 0.8

    humidity = random.gauss(base_humidity, 10)

    return max(20, min(100, round(humidity)))


def generate_pressure():
    return round(random.gauss(1013, 8), 1)


def generate_wind_speed():
    # Небольшой ветер встречается чаще сильного.
    return round(random.expovariate(1 / 4), 1)


def generate_anomaly(temperature, humidity, pressure, wind_speed):
    if random.random() >= 0.02:
        return temperature, humidity, pressure, wind_speed, 0, ""

    anomaly_type = random.choice([
        "extreme_temperature",
        "extreme_humidity",
        "extreme_pressure",
        "extreme_wind"
    ])

    if anomaly_type == "extreme_temperature":
        temperature += random.choice([-1, 1]) * random.uniform(12, 20)

    elif anomaly_type == "extreme_humidity":
        humidity = random.choice([random.randint(5, 15), random.randint(95, 100)])

    elif anomaly_type == "extreme_pressure":
        pressure += random.choice([-1, 1]) * random.uniform(25, 40)

    elif anomaly_type == "extreme_wind":
        wind_speed += random.uniform(20, 35)

    return (
        round(temperature, 1),
        max(0, min(100, round(humidity))),
        round(pressure, 1),
        round(wind_speed, 1),
        1,
        anomaly_type
    )


def determine_weather_type(humidity, wind_speed):
    if wind_speed >= 15:
        return "Windy"

    if humidity >= 85:
        return "Rainy"

    if humidity >= 65:
        return "Cloudy"

    return "Clear"


def generate_reading(station):
    station_id, city, latitude, longitude = station

    utc_now = datetime.now(timezone.utc)

    utc_offset = CITY_UTC_OFFSETS[city]
    local_time = utc_now + timedelta(hours=utc_offset)

    temperature = generate_temperature(city, local_time)
    humidity = generate_humidity(temperature)
    pressure = generate_pressure()
    wind_speed = generate_wind_speed()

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

        while True:
            readings = []

            for _ in range(batch_size):
                station = choose_station(stations)
                reading = generate_reading(station)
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

            time.sleep(interval)

    except KeyboardInterrupt:
        print("\nПолучен сигнал остановки генератора.")

    finally:
        if client is not None:
            client.close()

        print("Генератор остановлен.")


if __name__ == "__main__":
    main()
