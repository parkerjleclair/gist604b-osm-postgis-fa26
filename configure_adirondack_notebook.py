"""Convert the copied Arizona notebook to the Adirondack road-waterway analysis.

Run from the root of gist604b-osm-postgis-fa26:
    python configure_adirondack_notebook.py

Only writes the Adirondack notebook and sql/adirondacks/*.sql.
Does not download data, alter PostgreSQL, or run any SQL.
"""
import json
from pathlib import Path

ROOT = Path.cwd()
NOTEBOOK = ROOT / 'notebooks' / 'osm_postgis_adirondacks.ipynb'
SQLDIR = ROOT / 'sql' / 'adirondacks'
if not NOTEBOOK.exists():
    raise SystemExit(f'Missing notebook: {NOTEBOOK}. Run this script from your repo root.')
SQLDIR.mkdir(parents=True, exist_ok=True)
nb = json.loads(NOTEBOOK.read_text(encoding='utf-8'))
if not isinstance(nb.get('cells'), list):
    raise SystemExit('The file does not appear to be a valid notebook.')

def md(s):
    return {'cell_type': 'markdown', 'metadata': {}, 'source': s.strip('\n').splitlines(keepends=True)}

def code(s):
    return {'cell_type': 'code', 'metadata': {}, 'execution_count': None, 'outputs': [], 'source': s.strip('\n').splitlines(keepends=True)}

SQL = {
'01_adirondack_waterways.sql': '''-- Query 1: Mapped rivers and streams inside Adirondack Park.
-- Input table waterways_park contains geometries clipped to the park in EPSG:26918.
-- Only mapped OSM waterway types 'river' and 'stream' are included.
SELECT
    osm_id, name, fclass,
    ST_Length(geom) / 1000.0 AS length_km,
    geom
FROM waterways_park
WHERE fclass IN ('river', 'stream')
  AND NOT ST_IsEmpty(geom);
''',
'02_adirondack_roads_by_class.sql': '''-- Query 2: Total kilometers of mapped road/track features by OSM fclass.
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
''',
'03_adirondack_waterways_near_roads.sql': '''-- Query 3: River/stream portions within 100 meters of mapped motor roads.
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
'''
}
for name, content in SQL.items():
    (SQLDIR / name).write_text(content, encoding='utf-8')

nb['cells'] = [
md('''# Adirondack Road Salt Exposure: OSM & PostGIS Spatial Analysis

Adirondack Park in northern New York contains extensive surface-water and roadway networks. Winter deicing salt can reach waterways through roadside runoff and drainage, so this project uses mapped proximity to screen for waterways that may warrant closer water-quality investigation. Road proximity **does not measure chloride concentrations or prove contamination**.

**Research questions**
1. Where are mapped rivers and streams within Adirondack Park?
2. How does total mapped road length vary by OSM road classification?
3. How much mapped river and stream length falls within 100 meters of selected motor-road classes?

**Data sources:** Geofabrik New York OSM extract (roads, waterways) and Adirondack Park Agency park boundary. OSM coverage and road salting practices are not necessarily complete. The analysis clips features to the park boundary and uses EPSG:26918 for metric measurements. All results describe the snapshot of OSM downloaded for this assignment.'''),
md('''## Step 0: Select the Correct Python Kernel

Use the same `python-gis-postgis-development (.venv)` kernel as your Arizona notebook. Run code cells from the notebook's `notebooks/` directory.'''),
md('''## Step 1: Prepare the Database

**Prerequisites:** Import the official Adirondack Park polygon into `adirondacks.adirondack_boundary` with geometry column `geom` and SRID 4326 (already completed). Download and verify the New York Geofabrik shapefile ZIP into `data/adirondacks/` before enabling setup.

Set `RUN_SETUP=True` **only if** the raw `roads` and `waterways` tables have not yet been imported. `setup_osm_postgis()` uses `shp2pgsql -d`, which replaces selected existing tables. It does not replace `adirondack_boundary`.

Set `PREPARE_LAYERS=True` after the OSM import to create clipped and projected tables `roads_park` and `waterways_park`. This processing can take time. It replaces only these two derived tables. Set it to `False` when rerunning just the analysis.'''),
code('''from pathlib import Path
import sys

# This notebook is intended to run with notebooks/ as its working directory.
print('Working directory:', Path.cwd())
assert Path('../src/setup_osm_postgis.py').exists(), 'Open this notebook with notebooks/ as the working directory.'
sys.path.insert(0, str(Path('..').resolve()))

RUN_SETUP = False  # Set True ONLY after New York ZIP is fully downloaded and verified
if RUN_SETUP:
    from src.setup_osm_postgis import setup_osm_postgis
    setup_osm_postgis(
        osm_url='https://download.geofabrik.de/north-america/us/new-york/new-york-latest-free.shp.zip',
        db_name='adirondacks',
        data_dir=Path('../data/adirondacks'),
        load_shapefiles=['roads', 'waterways']
    )
else:
    print('Skipping OSM import. Ensure roads and waterways already exist before running queries.')'''),
md('''### Prepare clipped Adirondack-only layers

The two commands below transform the park boundary and OSM features into **EPSG:26918 (meters)**, intersect the features with the official park polygon, and index the resulting line geometries. Keeping these reusable tables avoids repeating the costly spatial clip for each query. Run this once after the raw tables have been loaded.'''),
code('''from sqlalchemy import create_engine, text

engine = create_engine('postgresql+psycopg2://postgres:postgres@localhost:5432/adirondacks')
PREPARE_LAYERS = False  # Change to True ONCE after roads and waterways imports finish

if PREPARE_LAYERS:
    for raw, derived in [('roads', 'roads_park'), ('waterways', 'waterways_park')]:
        print(f'Clipping {raw} to {derived} ...')
        stmt = f\"\"\"
            DROP TABLE IF EXISTS {derived};
            CREATE TABLE {derived} AS
            WITH boundary AS (
              SELECT ST_Transform(geom, 26918) AS metric_geom,
                     geom AS geographic_geom
              FROM adirondack_boundary
            ), features AS (
              SELECT r.osm_id, r.name, r.fclass,
                ST_CollectionExtract(
                  ST_Intersection(ST_Transform(r.geom, 26918), b.metric_geom), 2
                ) AS geom
              FROM {raw} AS r
              CROSS JOIN boundary AS b
              WHERE ST_Intersects(r.geom, b.geographic_geom)
            )
            SELECT osm_id, name, fclass, geom
            FROM features WHERE NOT ST_IsEmpty(geom);
            CREATE INDEX {derived}_geom_gix ON {derived} USING GIST (geom);
            ANALYZE {derived};
        \"\"\"
        # Run each statement separately to work across SQLAlchemy/psycopg2 versions.
        with engine.begin() as connection:
            for statement in stmt.split(';'):
                if statement.strip():
                    connection.execute(text(statement))
        print(f'{derived} ready')
else:
    print('Skipping clipping. Set PREPARE_LAYERS=True once raw tables exist.')'''),
md('''## Step 2: Import Required Libraries'''),
code('''import geopandas as gpd
import pandas as pd
import matplotlib.pyplot as plt
from sqlalchemy import text
print('Libraries imported.')'''),
md('''## Step 3: Connect to the PostGIS Database

The engine connects to the existing `adirondacks` database. Check that all three source tables and the two derived layers exist before querying.'''),
code('''from sqlalchemy import inspect
print('Database:', engine.url.database)
print('Required tables:', ['adirondack_boundary', 'roads', 'waterways', 'roads_park', 'waterways_park'])
existing = set(inspect(engine).get_table_names(schema='public'))
missing = set(['adirondack_boundary', 'roads', 'waterways', 'roads_park', 'waterways_park']) - existing
if missing:
    raise RuntimeError(f'Missing tables: {sorted(missing)}. Finish OSM import and set PREPARE_LAYERS=True before running analyses.')'''),
md('''## Step 4: Run Query 1 — Adirondack rivers and streams'''),
code('''query_1_sql = Path('../sql/adirondacks/01_adirondack_waterways.sql').read_text(encoding='utf-8')
query_1_results = gpd.read_postgis(query_1_sql, engine, geom_col='geom')
print('Mapped river/stream records:', len(query_1_results))
print('Mapped length (km):', round(query_1_results['length_km'].sum(), 2))
display(query_1_results[['name','fclass','length_km']].head(10))'''),
md('''## Step 5: Visualize and Interpret Query 1'''),
code('''fig, ax = plt.subplots(figsize=(10, 10))
query_1_results.plot(ax=ax, linewidth=0.35, color='steelblue')
ax.set_title('Mapped rivers and streams within Adirondack Park')
ax.set_axis_off()
plt.show()
print(query_1_results.groupby('fclass')['length_km'].agg(['count','sum']).round(2))'''),
md('''**Query 1 interpretation (complete after running):** Describe the spatial distribution of mapped rivers and streams in 2–3 sentences, using the returned feature counts and lengths. Explain that OSM does not provide a complete hydrologic inventory.'''),
md('''## Step 6: Run Query 2 — Road length by classification'''),
code('''query_2_sql = Path('../sql/adirondacks/02_adirondack_roads_by_class.sql').read_text(encoding='utf-8')
query_2_results = pd.read_sql_query(text(query_2_sql), engine)
display(query_2_results)
print('Total mapped road/track length (km):', round(query_2_results['total_road_km'].sum(), 2))'''),
md('''## Step 7: Visualize and Interpret Query 2'''),
code('''plot_df = query_2_results.nlargest(15, 'total_road_km').sort_values('total_road_km')
fig, ax = plt.subplots(figsize=(10, 7))
ax.barh(plot_df['fclass'], plot_df['total_road_km'])
ax.set_xlabel('Mapped road length in Adirondack Park (km)')
ax.set_title('Road length by OSM classification — top 15 classes')
plt.tight_layout()
plt.show()'''),
md('''**Query 2 interpretation (complete after running):** Summarize which road categories contribute the most mapped length in 2–3 sentences. Note that road classification is not a reliable indicator of salt application or plowing practices.'''),
md('''## Step 8: Run Query 3 — Waterways within 100 m of selected roads

The SQL dissolves overlapping 100-meter buffers around selected mapped motor-road classes and intersects those buffers with river/stream segments. It measures the **portions** of mapped waterways inside those buffers. This spatial screening metric is not a chloride measurement, hydrologic runoff model, or proof of contamination.'''),
code('''query_3_sql = Path('../sql/adirondacks/03_adirondack_waterways_near_roads.sql').read_text(encoding='utf-8')
query_3_results = gpd.read_postgis(query_3_sql, engine, geom_col='geom')
print('Waterway fragments within 100 m of selected roads:', len(query_3_results))
print('Exposure-zone waterway length (km):', round(query_3_results['exposure_length_km'].sum(), 2))
display(query_3_results[['name','fclass','exposure_length_km']].head(10))'''),
md('''## Step 9: Visualize and Interpret Query 3'''),
code('''fig, ax = plt.subplots(figsize=(10, 10))
query_1_results.plot(ax=ax, color='lightsteelblue', linewidth=0.4, label='All mapped waterways')
query_3_results.plot(ax=ax, color='darkorange', linewidth=0.9, label='Within 100 m of selected roads')
ax.set_title('Mapped river and stream segments near roads — Adirondack Park')
ax.set_axis_off()
plt.show()
print('Total mapped river/stream km:', round(query_1_results['length_km'].sum(), 2))
print('Within 100 m km:', round(query_3_results['exposure_length_km'].sum(), 2))
print('Fraction of mapped length near selected roads (%):',
      round(100 * query_3_results['exposure_length_km'].sum() / query_1_results['length_km'].sum(), 2)
      if query_1_results['length_km'].sum() else 'n/a')'''),
md('''**Query 3 interpretation (complete after running):** Describe the calculated waterway length and percentage within the 100-meter zones in 2–3 sentences. Explain that actual chloride exposure depends on salting frequency, surface runoff, road drainage, groundwater transport, terrain and other factors; mapped proximity alone does not measure salinity. The chosen 100-meter distance is exploratory, not an established chemical exposure threshold.'''),
md('''## Step 10: Close the connection'''),
code('''engine.dispose()
print('Database connection closed.')'''),
md('''### Data and methodological limitations

OpenStreetMap is a community-maintained dataset with variable completeness. Geofabrik `fclass` values and feature coverage reflect the data extract at the time of download. The Adirondack Park Agency polygon defines the clipping region. EPSG:26918 provides approximate meter-based distances for this regional screening study. The study does not include actual chloride monitoring, road-salt application quantities, elevation-derived drainage, culverts, or hydrologic connectivity.\n\n**Before submitting:** Replace the three interpretation placeholders with 2–3 sentences each grounded in notebook results, verify all outputs, and commit the SQL files and notebook with a descriptive Git message.''')
]
nb['metadata']['language_info'] = nb.get('metadata', {}).get('language_info', {'name':'python'})
NOTEBOOK.write_text(json.dumps(nb, indent=1, ensure_ascii=False) + '\n', encoding='utf-8')
print('Created / updated:', NOTEBOOK.relative_to(ROOT))
for name in SQL:
    print('Created / updated:', (SQLDIR / name).relative_to(ROOT))
print('Notebook has', len(nb['cells']), 'cells. No database or download commands were executed.')
