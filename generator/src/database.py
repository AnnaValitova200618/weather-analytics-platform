
import os
import time

import clickhouse_connect

from config import (
    GENERATOR_RETRY_ATTEMPTS,
    GENERATOR_RETRY_DELAY,
    READING_COLUMNS
)


def get_clickhouse_client():
    """Создаёт подключение к ClickHouse."""

    return clickhouse_connect.get_client(
        host=os.getenv("CLICKHOUSE_HOST", "localhost"),
        port=int(os.getenv("CLICKHOUSE_PORT", 8123)),
        username=os.getenv("CLICKHOUSE_USER"),
        password=os.getenv("CLICKHOUSE_PASSWORD"),
        database=os.getenv("CLICKHOUSE_DATABASE", "weather")
    )


def get_stations(client):
    """Получает список метеостанций из ClickHouse."""

    result = client.query(
        "SELECT station_id, city, latitude, longitude "
        "FROM stations ORDER BY station_id"
    )

    return result.result_rows


def prepare_batch(readings):
    """Преобразует наблюдения в пакет для записи."""

    return [
        [reading[column] for column in READING_COLUMNS]
        for reading in readings
    ]


def insert_batch_with_retry(client, batch):
    """Записывает пакет данных с повторными попытками."""

    for attempt in range(1, GENERATOR_RETRY_ATTEMPTS + 1):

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

            if attempt == GENERATOR_RETRY_ATTEMPTS:
                raise

            delay = GENERATOR_RETRY_DELAY * (2 ** (attempt - 1))

            print(
                f"Попытка {attempt}/{GENERATOR_RETRY_ATTEMPTS} "
                f"не удалась. Повтор через {delay} сек."
            )

            time.sleep(delay)

    return client
