-- Query 3: River/stream portions within 100 meters of mapped motor roads.
-- We exclude pedestrian paths, tracks, and other access types that may not be salted.
-- This is a screening indicator only; proximity does not prove chloride pollution.
-- Input geometries have been clipped to Adirondack Park in EPSG:26918.
-- ST_UnaryUnion dissolves overlapping road buffers to avoid double-counting.
WITH road_buffer AS (
    SELECT ST_UnaryUnion(ST_Collect(ST_Buffer(geom, 100))) AS geom
    FROM roads_park
    WHERE fclass IN (
        'motorway', 'motorway_link', 'trunk', 'trunk_link',
        'primary', 'primary_link', 'secondary', 'secondary_link',
        'tertiary', 'tertiary_link', 'residential', 'unclassified',
        'living_street', 'service'
    )
), exposure_segments AS (
    SELECT
        w.osm_id, w.name, w.fclass,
        ST_CollectionExtract(ST_Intersection(w.geom, b.geom), 2) AS geom
    FROM waterways_park AS w
    CROSS JOIN road_buffer AS b
    WHERE w.fclass IN ('river', 'stream')
      AND ST_Intersects(w.geom, b.geom)
)
SELECT
    osm_id, name, fclass,
    ST_Length(geom) / 1000.0 AS exposure_length_km,
    geom
FROM exposure_segments
WHERE NOT ST_IsEmpty(geom);
