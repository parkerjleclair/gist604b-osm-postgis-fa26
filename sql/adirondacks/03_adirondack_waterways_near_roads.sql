
-- Query 3: Adirondack waterways within 100 meters of roads
-- Purpose: Identify river and stream portions potentially
-- exposed to road-salt runoff.
--
-- Uses spatial indexes to find nearby roads before buffering.
-- Dissolves overlapping buffers locally for each waterway.
-- Proximity is a screening indicator, not proof of pollution.
-- Geometries use EPSG:26918 (meters).

SELECT
    w.osm_id,
    w.name,
    w.fclass,
    ST_Length(exposure.geom) / 1000.0 AS exposure_length_km,
    exposure.geom
FROM waterways_park AS w

JOIN LATERAL (
    SELECT
        ST_CollectionExtract(
            ST_Intersection(
                w.geom,
                ST_UnaryUnion(
                    ST_Collect(ST_Buffer(r.geom, 100))
                )
            ),
            2
        ) AS geom
    FROM roads_park AS r
    WHERE r.geom && ST_Expand(w.geom, 100)
      AND ST_DWithin(w.geom, r.geom, 100)
) AS exposure ON TRUE

WHERE w.fclass IN ('river', 'stream')
  AND exposure.geom IS NOT NULL
  AND NOT ST_IsEmpty(exposure.geom);
