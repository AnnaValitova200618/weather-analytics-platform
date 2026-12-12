-- Bounded sample; no generator labels are used to select observations.
SELECT reading_id, station_id, timestamp, temperature, humidity,
       pressure, wind_speed, is_anomaly, anomaly_type
FROM weather.weather_readings
ORDER BY timestamp DESC, reading_id DESC
LIMIT 50000;
