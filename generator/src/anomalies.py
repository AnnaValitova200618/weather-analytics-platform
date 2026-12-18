
import random


def generate_anomaly(temperature, humidity, pressure, wind_speed):
    """С вероятностью 2% изменяет один из погодных показателей."""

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
        humidity = random.choice([
            random.randint(5, 15),
            random.randint(95, 100)
        ])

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
