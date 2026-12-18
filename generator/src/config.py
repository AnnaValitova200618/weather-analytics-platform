import os
from dotenv import load_dotenv

load_dotenv()


# Порядок столбцов для записи в ClickHouse.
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


# Интервалы и параметры генератора.
GENERATOR_INTERVAL = int(os.getenv("GENERATOR_INTERVAL", 10))
GENERATOR_BATCH_SIZE = int(os.getenv("GENERATOR_BATCH_SIZE", 10))

GENERATOR_RETRY_ATTEMPTS = int(
    os.getenv("GENERATOR_RETRY_ATTEMPTS", 5)
)

GENERATOR_RETRY_DELAY = int(
    os.getenv("GENERATOR_RETRY_DELAY", 2)
)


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