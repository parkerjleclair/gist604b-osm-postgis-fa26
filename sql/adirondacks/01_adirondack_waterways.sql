-- Query 1: Mapped rivers and streams inside Adirondack Park.
-- Input table waterways_park contains geometries clipped to the park in EPSG:26918.
-- Only mapped OSM waterway types 'river' and 'stream' are included.
SELECT
    osm_id, name, fclass,
    ST_Length(geom) / 1000.0 AS length_km,
    geom
FROM waterways_park
WHERE fclass IN ('river', 'stream')
  AND NOT ST_IsEmpty(geom);
