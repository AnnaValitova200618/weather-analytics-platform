
import os
from datetime import datetime, timezone
import time

from config import GENERATOR_INTERVAL, GENERATOR_BATCH_SIZE
from database import (
    get_clickhouse_client,
    get_stations,
    prepare_batch,
    insert_batch_with_retry
)
from generator import generate_reading


def main():
    """Запускает основной цикл генерации погодных данных."""

    client = None

    print("Запуск генератора погоды...")
    print(f"Интервал: {GENERATOR_INTERVAL} сек.")
    print(f"Размер пакета: {GENERATOR_BATCH_SIZE}")
    print("Для остановки нажмите Ctrl+C.\n")

    try:
        # Подключение к ClickHouse.
        client = get_clickhouse_client()

        # Получение списка метеостанций.
        stations = get_stations(client)

        if not stations:
            raise RuntimeError("В ClickHouse нет метеостанций!")

        print(f"Загружено метеостанций: {len(stations)}\n")

        seed = int(os.getenv('GENERATOR_SEED') or 42)
        batch_number = 0
        while True:
            batch_time = datetime.now(timezone.utc).replace(microsecond=0)
            readings = []

            # Формирование пакета наблюдений.
            for index in range(GENERATOR_BATCH_SIZE):
                station = stations[(seed + batch_number * GENERATOR_BATCH_SIZE + index) % len(stations)]
                reading = generate_reading(station, batch_time, seed, index)
                readings.append(reading)

            # Подготовка и запись пакета.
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
            time.sleep(GENERATOR_INTERVAL)

    except KeyboardInterrupt:
        print("\nПолучен сигнал остановки генератора.")

    finally:
        if client is not None:
            client.close()

        print("Генератор остановлен.")


if __name__ == "__main__":
    main()
