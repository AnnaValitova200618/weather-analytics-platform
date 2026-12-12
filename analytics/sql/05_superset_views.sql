-- Explicit setup step; does not modify existing tables or generator.
CREATE VIEW IF NOT EXISTS weather.analytics_readings AS
SELECT r.*, s.city
FROM weather.weather_readings r
LEFT JOIN weather.stations s ON r.station_id = s.station_id;

CREATE VIEW IF NOT EXISTS weather.analytics_hourly AS
SELECT h.station_id, s.city, h.hour,
       avgMerge(h.avg_temperature) AS avg_temperature,
       countMerge(h.readings_count) AS readings_count
FROM weather.hourly_weather h
LEFT JOIN weather.stations s ON h.station_id = s.station_id
GROUP BY h.station_id, s.city, h.hour;
