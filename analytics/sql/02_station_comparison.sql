-- Observation-weighted statistics over all available history.
SELECT r.station_id, s.city, count() AS readings_count,
       min(r.timestamp) AS first_reading, max(r.timestamp) AS last_reading,
       avg(r.temperature) AS avg_temperature,
       avg(r.humidity) AS avg_humidity,
       avg(r.pressure) AS avg_pressure,
       avg(r.wind_speed) AS avg_wind_speed
FROM weather.weather_readings AS r
LEFT JOIN weather.stations AS s ON r.station_id = s.station_id
GROUP BY r.station_id, s.city
ORDER BY avg_temperature DESC, r.station_id;
