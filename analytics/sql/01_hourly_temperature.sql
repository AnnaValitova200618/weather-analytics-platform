-- Hourly aggregate states must be merged, not averaged as scalar values.
SELECT h.station_id, s.city, h.hour,
       avgMerge(h.avg_temperature) AS avg_temperature,
       minMerge(h.min_temperature) AS min_temperature,
       maxMerge(h.max_temperature) AS max_temperature,
       countMerge(h.readings_count) AS readings_count
FROM weather.hourly_weather AS h
LEFT JOIN weather.stations AS s ON h.station_id = s.station_id
GROUP BY h.station_id, s.city, h.hour
ORDER BY h.hour, h.station_id;
