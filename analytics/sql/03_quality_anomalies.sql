-- Independent data-quality checks; injected labels do not drive detection.
SELECT reading_id, station_id, timestamp, temperature, humidity,
       pressure, wind_speed, is_anomaly, anomaly_type,
       arrayFilter(reason -> reason != '', [
           if(NOT isFinite(temperature), 'non_finite_temperature', ''),
           if(humidity > 100, 'humidity_above_100', ''),
           if(NOT isFinite(pressure) OR pressure <= 0, 'invalid_pressure', ''),
           if(NOT isFinite(wind_speed) OR wind_speed < 0, 'invalid_wind_speed', '')
       ]) AS detected_reasons
FROM weather.weather_readings
WHERE NOT isFinite(temperature)
   OR humidity > 100
   OR NOT isFinite(pressure) OR pressure <= 0
   OR NOT isFinite(wind_speed) OR wind_speed < 0
ORDER BY timestamp, station_id;
