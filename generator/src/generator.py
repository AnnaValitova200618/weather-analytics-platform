
import os
import clickhouse_connect
from dotenv import load_dotenv


# Загружаем настройки из .env
load_dotenv()

#Создаёт подключение к ClickHouse.
def get_clickhouse_client():
    client = clickhouse_connect.get_client(
        host=os.getenv("CLICKHOUSE_HOST"),
        port=int(os.getenv("CLICKHOUSE_PORT", 8123)),
        username=os.getenv("CLICKHOUSE_USER"),
        password=os.getenv("CLICKHOUSE_PASSWORD"),
        database=os.getenv("CLICKHOUSE_DATABASE", "weather")
    )
    return client


def main():
    client = get_clickhouse_client()
    result = client.query("SELECT 1")
    print("Подключение к ClickHouse успешно!")
    print("Результат проверки:", result.result_rows)
    client.close()


if __name__ == "__main__":
    main()
