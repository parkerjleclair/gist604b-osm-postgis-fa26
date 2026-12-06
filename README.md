# OpenStreetMap and PostGIS: Spatial Analysis of Adirondack Freshwater Proximity

**Student:** Parker LeClair  
**Course:** GIST 604B – Open Source GIS  
**Module:** 5 – OpenStreetMap and PostGIS  
**University of Arizona**  
**Semester:** Fall 2026

## Project Description

This repository contains spatial database and geographic analysis workflows developed using OpenStreetMap (OSM), PostgreSQL, PostGIS, Python, and GeoPandas. The coursework includes spatial SQL exercises using Arizona OpenStreetMap data and an independent environmental analysis examining the proximity of mapped roads to rivers and streams within Adirondack Park, New York.

The Adirondack analysis identifies geographic locations where freshwater features occur near selected roads, providing a preliminary screening inventory for future investigation of potential road-salt impacts rather than a measurement of environmental contamination.

## Tools and Technologies

- **PostgreSQL 15** – Relational database management
- **PostGIS 3.3** – Spatial SQL, geometry processing, and geographic analysis
- **OpenStreetMap / Geofabrik** – Road and freshwater feature datasets
- **Python** – Data processing and workflow automation
- **GeoPandas** – Geospatial data processing and visualization
- **Jupyter Notebook** – Interactive analysis and presentation of results
- **Docker and Docker Compose** – Containerized PostGIS database
- **GitHub Codespaces / VS Code** – Development environment
- **SQL** – Spatial queries, filtering, aggregation, and geometry operations
- **Git and GitHub** – Version control and project documentation

## What I Did

- Configured a containerized PostgreSQL/PostGIS environment and developed a reusable workflow for downloading and importing OpenStreetMap spatial datasets.
- Completed five Arizona-based spatial SQL analyses involving restaurants, parks, roads, railways, and county-level amenities.
- Imported OpenStreetMap road and waterway features and the official Adirondack Park boundary into PostGIS, then clipped and projected the datasets for spatial analysis.
- Developed spatial queries to calculate road lengths by classification and identify river and stream segments within 100 meters of selected roads.
- Produced maps, charts, and numerical summaries to communicate results and evaluate the limitations of using geographic proximity as an environmental screening indicator.

## Independent Project: Adirondack Road–Freshwater Proximity Analysis

### Background and Research Objective

Winter road maintenance can introduce dissolved salts into freshwater environments through surface runoff, drainage systems, and groundwater transport. Elevated chloride concentrations may affect aquatic ecosystems, making the geographic relationship between transportation infrastructure and freshwater features relevant to environmental screening.

This project examines mapped roads and waterways within Adirondack Park, New York, to identify river and stream segments located within 100 meters of selected roads.

The analysis does not establish whether those roads are salted or whether nearby freshwater features are contaminated.

### Research Questions

1. Where are mapped rivers and streams distributed throughout Adirondack Park?
2. How does total mapped road length vary by OpenStreetMap road classification?
3. How much mapped river and stream length falls within 100 meters of selected roads?

### Data Sources

**OpenStreetMap — Geofabrik**

New York State OpenStreetMap shapefile extract containing road and waterway features.

[Download New York OpenStreetMap data](https://download.geofabrik.de/north-america/us/new-york.html)

OpenStreetMap data © OpenStreetMap contributors, available under the Open Database License (ODbL).

**New York State Adirondack Park Agency**

Official Adirondack Park boundary polygon, commonly referred to as the Adirondack Blue Line.

[Adirondack Park Agency GIS Data](https://apa.ny.gov/planning/gis/downloads.html)

The boundary was obtained from the agency's published GIS feature service.

### Methodology

Spatial analysis was performed using PostgreSQL/PostGIS, with Python and GeoPandas for data processing, visualization, and interpretation.

The workflow involved:

1. Downloading New York State OpenStreetMap shapefiles from Geofabrik.
2. Importing road and waterway datasets into a PostGIS database.
3. Importing the official Adirondack Park boundary polygon.
4. Clipping road and waterway geometries to the Adirondack Park boundary.
5. Reprojecting derived geometries to NAD83 / UTM Zone 18N (EPSG:26918) for meter-based measurements.
6. Selecting mapped rivers and streams using the OSM `river` and `stream` classifications.
7. Calculating total road length by classification.
8. Identifying river and stream portions within 100 meters of selected roads using spatial proximity, buffering, and intersection operations.
9. Generating maps and charts to summarize the results.

The analysis used seven road classifications:

`motorway`, `trunk`, `primary`, `secondary`, `tertiary`, `residential`, and `unclassified`.

Other classifications, including service roads, access ramps, and pedestrian routes, were excluded.

To prevent overlapping road buffers from counting the same portion of an individual waterway multiple times, the proximity analysis used local unions of overlapping buffers before measuring the intersecting waterway geometry.

### Results

| Metric | Result |
|---|---:|
| Adirondack Park boundary area | 23,569.87 km² |
| Mapped rivers and streams | 4,732 features |
| Total mapped river and stream length | 7,354.73 km |
| Selected road network | 14,102 features |
| Total selected road length | 11,872.41 km |
| Waterway features with portions within 100 m of selected roads | 2,116 |
| Waterway length within 100 m of selected roads | 1,009.59 km |
| **Percentage of mapped waterway length within 100 m of roads** | **13.73%** |

Approximately **1,009.59 km of mapped rivers and streams, representing 13.73% of the mapped river and stream network**, lies within 100 meters of the selected road network.

Residential roads account for the largest proportion of the selected road network by length, followed by unclassified, primary, and tertiary roads.

These results identify geographic locations where additional investigation of potential road-salt impacts may be warranted.

### Visualizations

The independent Adirondack analysis notebook includes three primary visualizations:

- **Waterway distribution map:** Mapped rivers and streams throughout Adirondack Park.
- **Road classification chart:** Total selected road length by OpenStreetMap classification.
- **Road–waterway proximity map:** River and stream segments located within 100 meters of selected roads.

The maps include the Adirondack Blue Line, legends, scale bars, and north arrows.

### Related Interactive WebGIS

The Adirondack analysis also provided the foundation for a subsequent Leaflet-based web mapping project developed for Assignment 6.

**[Explore the interactive Adirondack Road–Freshwater Proximity Inventory](https://parkerjleclair.github.io/gist604b-webgis-leaflet-fa26/)**

**[View the Assignment 6 GitHub repository](https://github.com/parkerjleclair/gist604b-webgis-leaflet-fa26)**

The interactive application expands the geographic inventory to include mapped waterbodies, waterway proximity segments, selected roads, and mapped road–waterway intersections.

### Limitations

This analysis is intended as a preliminary geographic screening tool.

OpenStreetMap is a community-maintained dataset. Completeness, classification, and positional accuracy can vary, and some smaller streams or minor roads may be missing or incompletely mapped.

Road classifications do not indicate which roads receive winter salt, how much salt is applied, or how frequently roads are maintained.

The 100-meter distance is an exploratory proximity threshold, not an established environmental exposure boundary. Chloride transport depends on factors including salt application rates, drainage infrastructure, topography, surface runoff, groundwater movement, and hydrologic connectivity.

No field measurements of chloride concentrations, water-quality sampling, or hydrologic transport modeling were conducted. Geographic proximity therefore should not be interpreted as evidence of actual contamination.

## Arizona OpenStreetMap and PostGIS Analysis

The Arizona component of this repository demonstrates foundational spatial SQL and database operations using statewide OpenStreetMap data.

Five analyses were developed:

1. **Restaurant location distribution** – Querying and summarizing restaurant locations.
2. **Park area by county** – Geographic measurement and county-level aggregation.
3. **Restaurant proximity to streets** – Distance-based spatial analysis.
4. **Railway density by county** – Spatial measurement and aggregation.
5. **County amenity synthesis** – Combining and summarizing mapped amenities.

These exercises demonstrate feature filtering, spatial intersections, proximity calculations, geographic measurements, spatial joins, and aggregation.

The Arizona analyses are executed and visualized through:

`notebooks/osm_postgis_queries.ipynb`

## How to View / Run

### View the Analysis

The repository's SQL queries, Python source code, and Jupyter notebooks can be inspected directly on GitHub.

The main notebooks are:

- `notebooks/setup_osm_postgis.ipynb` – Database and data preparation workflow
- `notebooks/osm_postgis_queries.ipynb` – Arizona spatial SQL analyses
- `notebooks/osm_postgis_adirondacks.ipynb` – Independent Adirondack proximity analysis

### Development Environment

This project was developed in GitHub Codespaces using PostgreSQL 15 and PostGIS 3.3 in a Docker container.

The repository includes Docker and development container configuration files.

To reproduce the analysis, clone the repository or open it in GitHub Codespaces, then prepare the Python environment and database services.

### Start the PostGIS Container

From the repository root:

```bash
docker compose up -d
```

Verify that the database container is running:

```bash
docker ps
```

### Prepare the Spatial Databases

A reusable data preparation workflow is provided in:

`src/setup_osm_postgis.py`

This workflow supports database creation, enabling PostGIS, downloading and extracting Geofabrik shapefiles, and importing selected spatial datasets.

Setup is demonstrated in:

`notebooks/setup_osm_postgis.ipynb`

Two PostgreSQL databases were used:

- `arizona` – Original assignment analyses
- `adirondacks` – Independent Adirondack freshwater proximity analysis

The Adirondack analysis additionally requires the official park boundary in the `adirondack_boundary` table and the prepared spatial tables:

- `roads_park`
- `waterways_park`

The Adirondack notebook contains the clipping and preparation workflow. Its database setup and clipping controls can be enabled when preparing a new environment.

### Run the Analysis Notebooks

Open the appropriate notebook in VS Code or GitHub Codespaces, select the configured Python environment, and execute the cells after preparing the required database and spatial datasets.

**Arizona analysis:**

`notebooks/osm_postgis_queries.ipynb`

**Adirondack analysis:**

`notebooks/osm_postgis_adirondacks.ipynb`

The Adirondack notebook reads SQL queries from `sql/adirondacks/`, executes them against PostGIS, and generates maps, charts, and numerical summaries.

### Data Availability

Large downloaded datasets, extracted shapefiles, and running PostgreSQL databases are not stored in this repository.

Reproducing the analysis requires downloading the source data and preparing the corresponding PostGIS tables.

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

### Key Files and Directories

- **`.devcontainer/`** – GitHub Codespaces development configuration.
- **`notebooks/`** – Setup, Arizona analyses, and Adirondack analyses.
- **`sql/arizona/`** – Five Arizona OpenStreetMap SQL analysis scripts.
- **`sql/adirondacks/`** – SQL queries used for the independent Adirondack analysis.
- **`src/setup_osm_postgis.py`** – Reusable spatial database preparation code.
- **`configure_adirondack_notebook.py`** – Supporting notebook configuration script.
- **`docker-compose.yml`** – Container configuration for PostgreSQL/PostGIS.
- **`pyproject.toml`** – Python project configuration and dependencies.
- **`uv.lock`** – Locked Python dependencies for reproducibility.
- **`README.md`** – Project overview, methodology, results, and reproduction instructions.

## Skills Demonstrated

- Downloading and processing OpenStreetMap geospatial datasets
- Configuring PostgreSQL and PostGIS spatial databases
- Importing and transforming vector GIS data
- Working with coordinate reference systems and projected geometries
- Writing and executing spatial SQL queries
- Performing spatial joins, buffering, intersections, and proximity analyses
- Calculating geographic lengths, areas, and summary statistics
- Automating data preparation with Python
- Using GeoPandas and Jupyter notebooks for spatial visualization
- Creating maps and charts to communicate geographic analysis
- Evaluating the assumptions and limitations of preliminary environmental screening workflows

## Project Summary

This project demonstrates a geospatial workflow combining automated data acquisition, relational spatial databases, spatial SQL, Python analysis, and cartographic visualization.

The independent Adirondack analysis applies these techniques to an environmental research question: identifying mapped freshwater features near roads in a region where winter road maintenance and water-quality protection are important considerations.

The findings provide a geographic starting point for further investigation, not a verified assessment of road-salt application, chloride exposure, or freshwater contamination.
