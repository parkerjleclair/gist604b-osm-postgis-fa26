-- Query 2: Total kilometers of mapped road/track features by OSM fclass.
-- Input table roads_park contains geometries clipped to Adirondack Park in EPSG:26918.
-- These are mapped features; OSM does not record reliable road-salt application rates.
SELECT
    fclass,
    COUNT(*) AS feature_count,
    ROUND((SUM(ST_Length(geom)) / 1000.0)::numeric, 2) AS total_road_km
FROM roads_park
WHERE NOT ST_IsEmpty(geom)
GROUP BY fclass
ORDER BY total_road_km DESC;
