CREATE DATABASE IF NOT EXISTS weather;

USE weather;

-- Таблица метеостанций
CREATE TABLE IF NOT EXISTS stations
(
    station_id UInt32,
    city LowCardinality(String),
    latitude Float64,
    longitude Float64
)
ENGINE = MergeTree()
ORDER BY station_id;

-- Таблица показаний погоды
CREATE TABLE IF NOT EXISTS weather_readings
(
    reading_id UUID,
    station_id UInt32,
    timestamp DateTime('UTC'),

    temperature Float32,
    humidity UInt8,
    pressure Float32,
    wind_speed Float32,

    weather_type LowCardinality(String),

    is_anomaly UInt8 DEFAULT 0,
    anomaly_type LowCardinality(String) DEFAULT ''
)
ENGINE = MergeTree()
PARTITION BY toYYYYMM(timestamp)
ORDER BY (station_id, timestamp);

-- Таблица агрегированных данных
CREATE TABLE IF NOT EXISTS hourly_weather
(
    station_id UInt32,
    hour DateTime('UTC'),

    avg_temperature AggregateFunction(avg, Float32),
    min_temperature AggregateFunction(min, Float32),
    max_temperature AggregateFunction(max, Float32),

    avg_humidity AggregateFunction(avg, UInt8),
    min_humidity AggregateFunction(min, UInt8),
    max_humidity AggregateFunction(max, UInt8),

    avg_pressure AggregateFunction(avg, Float32),
    min_pressure AggregateFunction(min, Float32),
    max_pressure AggregateFunction(max, Float32),

    avg_wind_speed AggregateFunction(avg, Float32),
    min_wind_speed AggregateFunction(min, Float32),
    max_wind_speed AggregateFunction(max, Float32),

    readings_count AggregateFunction(count)
)
ENGINE = AggregatingMergeTree()
PARTITION BY toYYYYMM(hour)
ORDER BY (station_id, hour);

-- Материализованное представление
CREATE MATERIALIZED VIEW IF NOT EXISTS hourly_weather_mv
TO hourly_weather
AS
SELECT
    station_id,
    toStartOfHour(timestamp) AS hour,

    avgState(temperature) AS avg_temperature,
    minState(temperature) AS min_temperature,
    maxState(temperature) AS max_temperature,

    avgState(humidity) AS avg_humidity,
    minState(humidity) AS min_humidity,
    maxState(humidity) AS max_humidity,

    avgState(pressure) AS avg_pressure,
    minState(pressure) AS min_pressure,
    maxState(pressure) AS max_pressure,

    avgState(wind_speed) AS avg_wind_speed,
    minState(wind_speed) AS min_wind_speed,
    maxState(wind_speed) AS max_wind_speed,

    countState() AS readings_count

FROM weather_readings
GROUP BY
    station_id,
    hour;