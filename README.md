# GIST 604B – OpenStreetMap & PostGIS Spatial Analysis

**University of Arizona | Fall 2026**

This repository contains geographic information science workflows developed using Python, OpenStreetMap (OSM), PostgreSQL, PostGIS, and GeoPandas.

The project includes the original Arizona spatial analysis exercises and an independent analysis examining the proximity of roads to rivers and streams within Adirondack Park, New York, as a geographic indicator of potential road-salt exposure.

## Independent Project: Adirondack Road-Salt Exposure

### Project Overview

Road salt is widely used for winter road maintenance in New York State. While it improves driving conditions, dissolved salt can enter freshwater ecosystems through surface runoff, drainage systems, and groundwater transport, potentially increasing chloride concentrations.

This project investigates the spatial relationship between mapped roads and waterways within Adirondack Park. Using OpenStreetMap data and the official Adirondack Park boundary, the analysis identifies river and stream segments located within 100 meters of selected roads.

The objective is to identify areas of potential exposure that may warrant further investigation, rather than measure or predict chloride contamination.

### Research Questions

1. Where are mapped rivers and streams distributed throughout Adirondack Park?
2. How does the total length of mapped roads vary by road classification?
3. How much mapped river and stream length falls within 100 meters of selected roads?

### Data Sources

**OpenStreetMap – Geofabrik**

New York State shapefile extract containing road and waterway features.

https://download.geofabrik.de/north-america/us/new-york.html

OpenStreetMap data © OpenStreetMap contributors, available under the Open Database License (ODbL).

**New York State Adirondack Park Agency**

Official Adirondack Park boundary polygon, commonly referred to as the *Adirondack Blue Line*.

https://apa.ny.gov/planning/gis/downloads.html

The boundary was obtained from the agency's published GIS feature service.

### Methodology

Spatial analysis was conducted using PostgreSQL/PostGIS, with Python and GeoPandas for data processing, visualization, and interpretation.

The workflow involved:

1. Downloading New York State OpenStreetMap shapefiles from Geofabrik.
2. Importing road and waterway datasets into a PostGIS database.
3. Importing the official Adirondack Park boundary polygon.
4. Clipping road and waterway geometries to Adirondack Park.
5. Reprojecting the derived geometries to NAD83 / UTM Zone 18N (EPSG:26918) for meter-based measurements.
6. Extracting mapped rivers and streams using the `river` and `stream` OSM classifications.
7. Calculating total road length by OSM classification.
8. Identifying portions of waterways within 100 meters of the selected road network using spatial proximity, buffering, and intersection operations.
9. Generating maps and charts to visualize the results.

The proximity analysis uses local unions of overlapping road buffers to avoid counting the same portion of an individual waterway more than once.

Seven road classifications were included: `motorway`, `trunk`, `primary`, `secondary`, `tertiary`, `residential`, and `unclassified`. Other classifications, including service roads, access ramps, and pedestrian routes, were excluded from the analysis.

### Results

| Metric | Result |
|---|---:|
| Adirondack Park boundary area | 23,569.87 km² |
| Mapped rivers and streams | 4,732 features |
| Total mapped river and stream length | 7,354.73 km |
| Selected road network | 14,102 features |
| Total selected road length | 11,872.41 km |
| Waterway features within 100 m of selected roads | 2,116 |
| Waterway length within 100 m of selected roads | 1,009.59 km |
| **Percentage of mapped waterway length within 100 m of roads** | **13.73%** |

The analysis found that approximately **1,009.59 km of mapped rivers and streams, representing 13.73% of the mapped waterway network, lies within 100 meters of the selected road network**.

Residential roads account for the largest proportion of the selected road network by length, followed by unclassified, primary, and tertiary roads.

The results highlight geographic locations where further investigation of possible road-salt impacts could be valuable.

### Visualizations

The independent analysis notebook contains three visualizations:

- **Waterway distribution map:** Mapped rivers and streams within Adirondack Park.
- **Road classification chart:** Total road length by OpenStreetMap classification.
- **Road–waterway proximity map:** River and stream segments within 100 meters of selected roads.

The maps include the Adirondack Blue Line in navy blue, legends, scale bars, and north arrows.

### Limitations

This analysis is intended as a preliminary geographic screening tool.

OpenStreetMap is a community-maintained dataset with variable completeness and positional accuracy. Smaller streams and minor roads may be missing or incompletely mapped.

Road classifications do not indicate which roads receive winter salt, the quantity applied, or the frequency of maintenance.

The 100-meter distance is an exploratory threshold and does not represent a scientifically established chloride exposure boundary. Actual chloride transport depends on road-salt application rates, drainage infrastructure, topography, surface runoff, groundwater movement, and hydrologic connectivity.

No water-quality measurements, chloride concentrations, or hydrologic flow models were included. Consequently, the proximity results should not be interpreted as evidence of actual contamination.

## Arizona OSM & PostGIS Analysis

The Arizona portion of this repository demonstrates foundational spatial SQL and database operations using statewide OpenStreetMap data.

The prepared SQL analyses include:

1. Restaurant location distribution
2. Park area by county
3. Restaurant proximity to streets
4. Railway density by county
5. County amenity synthesis

These exercises demonstrate feature filtering, spatial intersections, distance calculations, geographic measurements, spatial joins, and aggregation.

The analyses are executed and visualized through `notebooks/osm_postgis_queries.ipynb`.

## Repository Structure

```text
.
├── .devcontainer/
│   ├── Dockerfile
│   └── devcontainer.json
├── notebooks/
│   ├── setup_osm_postgis.ipynb
│   ├── osm_postgis_queries.ipynb
│   └── osm_postgis_adirondacks.ipynb
├── sql/
│   ├── arizona/
│   │   ├── 01_osm_restaurant_distribution.sql
│   │   ├── 02_osm_park_area_by_county.sql
│   │   ├── 03_osm_restaurants_near_streets.sql
│   │   ├── 04_osm_railway_density_by_county.sql
│   │   └── 05_osm_county_amenity_synthesis.sql
│   └── adirondacks/
│       ├── 01_adirondack_waterways.sql
│       ├── 02_adirondack_roads_by_class.sql
│       └── 03_adirondack_waterways_near_roads.sql
├── src/
│   └── setup_osm_postgis.py
├── configure_adirondack_notebook.py
├── docker-compose.yml
├── pyproject.toml
├── uv.lock
└── README.md
```

## Environment and Setup

This project was developed using GitHub Codespaces with PostgreSQL 15 and PostGIS 3.3 running in a Docker container.

### Start the PostGIS Container

From the repository root, run:

```bash
docker compose up -d
```

Confirm the database container is running:

```bash
docker ps
```

### Set Up the Spatial Databases

The repository contains a reusable Python setup function in:

`src/setup_osm_postgis.py`

The function creates a PostgreSQL database, enables PostGIS, downloads and extracts Geofabrik shapefiles, and imports selected spatial datasets.

The setup workflow is demonstrated in:

`notebooks/setup_osm_postgis.ipynb`

Two databases were used for this assignment:

- `arizona` — original assignment analyses
- `adirondacks` — independent road-salt exposure analysis

The Adirondack analysis additionally requires the official park boundary, stored in the `adirondack_boundary` table, and two clipped, projected spatial tables:

- `roads_park`
- `waterways_park`

The Adirondack notebook contains the clipping workflow. Database setup and clipping controls can be enabled when preparing a new environment.

### Run the Analysis Notebooks

Open the notebooks in VS Code or GitHub Codespaces, select the project's Python environment, and execute the notebook cells in order after preparing the required databases.

**Arizona analysis:**

`notebooks/osm_postgis_queries.ipynb`

**Adirondack analysis:**

`notebooks/osm_postgis_adirondacks.ipynb`

The Adirondack notebook reads SQL queries from `sql/adirondacks/`, executes them against PostGIS, and generates the figures and numerical summaries.

### Data Storage

Large downloaded datasets, extracted shapefiles, and the running PostgreSQL databases are not stored in this GitHub repository.

The repository contains the Python source code, SQL queries, Jupyter notebooks, and saved analysis outputs. Reproducing the analysis in a new environment requires downloading the source datasets and preparing the corresponding PostGIS tables.

## Project Summary

This assignment demonstrates an integrated geospatial workflow combining automated data acquisition, relational spatial databases, spatial SQL, Python analysis, and cartographic visualization.

The independent Adirondack analysis applies these techniques to a real environmental concern: the potential interaction between road-salt runoff and freshwater ecosystems in a region where road maintenance and water-quality protection are both important.
