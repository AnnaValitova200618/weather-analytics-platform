
import math
import random

from config import CITY_TEMPERATURES


def get_season(month):
    """Определяет сезон по номеру месяца."""

    if month in (12, 1, 2):
        return "winter"

    if month in (3, 4, 5):
        return "spring"

    if month in (6, 7, 8):
        return "summer"

    return "autumn"


def generate_temperature(city, local_time):
    """Генерирует температуру с учётом сезона и времени суток."""

    season = get_season(local_time.month)

    min_temp, max_temp = CITY_TEMPERATURES[city][season]

    # Суточное колебание: ночью прохладнее, днём теплее.
    daily_change = -4 * math.cos(
        2 * math.pi * (local_time.hour - 5) / 24
    )

    temperature = random.uniform(min_temp, max_temp) + daily_change

    return round(temperature, 1)


def generate_humidity(temperature):
    """Генерирует влажность с учётом температуры."""

    base_humidity = 75 - (temperature - 10) * 0.8

    humidity = random.gauss(base_humidity, 10)

    return max(20, min(100, round(humidity)))


def generate_pressure():
    """Генерирует атмосферное давление."""

    return round(random.gauss(1013, 8), 1)


def generate_wind_speed():
    """Генерирует скорость ветра."""

    return round(random.expovariate(1 / 4), 1)


def determine_weather_type(humidity, wind_speed):
    """Определяет условный тип погоды."""

    if wind_speed >= 15:
        return "Windy"

    if humidity >= 85:
        return "Rainy"

    if humidity >= 65:
        return "Cloudy"

    return "Clear"
