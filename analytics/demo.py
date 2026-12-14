"""Show live observation counts and hourly MV aggregates for the demonstration."""
import os
import clickhouse_connect

def main():
    client = clickhouse_connect.get_client(
        host=os.getenv("CLICKHOUSE_HOST", "localhost"),
        port=int(os.getenv("CLICKHOUSE_PORT", "8123")),
        username=os.getenv("CLICKHOUSE_USER", "weather_user"),
        password=os.environ["CLICKHOUSE_PASSWORD"],
        database="weather",
    )
    try:
        queries = [
            ("Observation counts", "SELECT count() AS observations, uniqExact(station_id) AS stations FROM weather_readings"),
            ("Hourly materialized aggregates", """SELECT station_id, hour,
                avgMerge(avg_temperature) AS temperature,
                countMerge(readings_count) AS readings
                FROM hourly_weather GROUP BY station_id, hour
                ORDER BY hour DESC, station_id LIMIT 10"""),
        ]
        for title, query in queries:
            print(title)
            print(client.query_df(query).to_string(index=False))
    finally:
        client.close()

if __name__ == "__main__":
    main()
