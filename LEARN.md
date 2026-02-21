# LEARN.md — Geospatial Analysis Deep Dive

> Educational companion to the Geospatial Analysis Dashboard project.
> Covers core concepts, algorithms, library syntax, and interview prep.

---

## Table of Contents

1. [Geospatial Fundamentals](#1-geospatial-fundamentals)
2. [Coordinate Reference Systems (CRS)](#2-coordinate-reference-systems-crs)
3. [Spatial Data Formats](#3-spatial-data-formats)
4. [GeoPandas: Core Syntax](#4-geopandas-core-syntax)
5. [Spatial Operations & Algorithms](#5-spatial-operations--algorithms)
6. [Visualization Stack](#6-visualization-stack)
7. [Statistical Spatial Analysis](#7-statistical-spatial-analysis)
8. [Real Estate Use Case Patterns](#8-real-estate-use-case-patterns)
9. [Interview Questions & Answers](#9-interview-questions--answers)
10. [Further Reading](#10-further-reading)

---

## 1. Geospatial Fundamentals

### What is Geospatial Data?

Geospatial data is any data that has a location component — a coordinate (latitude/longitude), an address, a region boundary, or a spatial relationship.

**Two primary types:**
- **Vector data**: Points, lines, polygons (e.g., property locations, roads, neighborhood boundaries)
- **Raster data**: Grid/pixel data (e.g., satellite imagery, elevation maps, temperature grids)

This project focuses entirely on vector data.

### Geometry Types (OGC Standard)

| Type | Description | Example |
|---|---|---|
| `Point` | Single coordinate (x, y) | Property location |
| `LineString` | Sequence of points forming a line | Road, river |
| `Polygon` | Closed area with interior | Neighborhood boundary, parcel |
| `MultiPolygon` | Collection of polygons | City boundary with islands |
| `GeometryCollection` | Mix of geometry types | Complex administrative regions |

```python
from shapely.geometry import Point, LineString, Polygon

# Create a point
prop = Point(-122.335, 47.608)  # (longitude, latitude) — note order!

# Create a polygon (neighborhood boundary)
neighborhood = Polygon([
    (-122.34, 47.61),
    (-122.33, 47.61),
    (-122.33, 47.60),
    (-122.34, 47.60),
    (-122.34, 47.61),  # close the ring
])

# Check containment
print(prop.within(neighborhood))  # True/False
```

---

## 2. Coordinate Reference Systems (CRS)

### Why CRS Matters

A CRS defines how coordinates map to locations on Earth. Using the wrong CRS (or mismatched CRSes) produces garbage results — distances measured in degrees instead of meters, spatial joins that miss by miles.

### Common CRS Codes

| EPSG Code | Name | Units | Use Case |
|---|---|---|---|
| `EPSG:4326` | WGS84 | Degrees | GPS, web APIs, GeoJSON |
| `EPSG:3857` | Web Mercator | Meters | Web maps (Google, OSM) |
| `EPSG:32610` | UTM Zone 10N | Meters | Accurate distances in US West |
| `EPSG:2926` | WA State Plane N | Feet | Local precision in Washington |

**Rule of thumb:**
- Use `EPSG:4326` for storing/sharing data
- Use a projected CRS (UTM or State Plane) for distance/area calculations
- Convert back to `EPSG:4326` for rendering on web maps

```python
import geopandas as gpd

gdf = gpd.read_file("data/properties.csv")

# Check current CRS
print(gdf.crs)  # EPSG:4326

# Reproject to UTM for accurate distance calculations
gdf_utm = gdf.to_crs(epsg=32610)

# Calculate area in square meters (only meaningful in projected CRS)
gdf_utm["area_sqm"] = gdf_utm.geometry.area

# Reproject back for mapping
gdf_wgs84 = gdf_utm.to_crs(epsg=4326)
```

### The Degrees vs. Meters Trap

```python
# WRONG: Buffer in degrees (inconsistent distances!)
gdf.geometry.buffer(0.01)  # ~1km near equator, ~700m at 45°N

# CORRECT: Buffer in meters after reprojection
gdf_utm = gdf.to_crs(epsg=32610)
gdf_utm.geometry.buffer(1000)  # Exactly 1km everywhere
gdf_buffered = gdf_utm.to_crs(epsg=4326)  # Convert back
```

---

## 3. Spatial Data Formats

### GeoJSON

Human-readable, JSON-based format. Standard for web mapping and APIs.

```json
{
  "type": "FeatureCollection",
  "features": [
    {
      "type": "Feature",
      "geometry": {
        "type": "Point",
        "coordinates": [-122.335, 47.608]
      },
      "properties": {
        "name": "Downtown Core",
        "median_price": 750000
      }
    }
  ]
}
```

- **Pros**: Human readable, universal API support, works natively with Plotly/Folium
- **Cons**: Verbose, large files, no spatial indexing

### Shapefile (.shp)

Legacy ESRI format — actually a collection of files (.shp, .shx, .dbf, .prj).

```python
gdf = gpd.read_file("neighborhoods.shp")  # GeoPandas handles all files
```

- **Pros**: Industry standard, widely supported
- **Cons**: Multi-file, 10-char column name limit, no UTF-8 by default

### CSV with Coordinates

```python
import pandas as pd
import geopandas as gpd
from shapely.geometry import Point

df = pd.read_csv("properties.csv")  # has lat, lon columns
geometry = [Point(lon, lat) for lat, lon in zip(df["lat"], df["lon"])]
gdf = gpd.GeoDataFrame(df, geometry=geometry, crs="EPSG:4326")
```

### GeoPackage (.gpkg)

Modern SQLite-based format. Recommended for most new projects.

```python
gdf.to_file("output.gpkg", driver="GPKG")
gdf = gpd.read_file("output.gpkg")
```

---

## 4. GeoPandas: Core Syntax

### GeoDataFrame Basics

A GeoDataFrame is a Pandas DataFrame with a special `geometry` column.

```python
import geopandas as gpd
import pandas as pd
from shapely.geometry import Point

# Create from CSV
df = pd.read_csv("properties.csv")
gdf = gpd.GeoDataFrame(
    df,
    geometry=gpd.points_from_xy(df["lon"], df["lat"]),
    crs="EPSG:4326"
)

# Key attributes
print(gdf.crs)                    # CRS info
print(gdf.geometry.geom_type)     # Series of geometry types
print(gdf.total_bounds)           # [minx, miny, maxx, maxy]
print(gdf.geometry.is_valid.all())  # Check for invalid geometries
```

### Essential GeoDataFrame Operations

```python
# Spatial filtering — get properties within a polygon
mask_area = gpd.GeoDataFrame(geometry=[some_polygon], crs="EPSG:4326")
props_in_area = gpd.sjoin(gdf_props, mask_area, predicate="within")

# Spatial join — attach neighborhood name to each property
joined = gpd.sjoin(
    gdf_props,           # point GeoDataFrame
    gdf_neighborhoods,   # polygon GeoDataFrame
    how="left",
    predicate="within"
)

# Buffer analysis — 500m radius around each property
gdf_utm = gdf.to_crs(epsg=32610)
gdf_utm["buffer"] = gdf_utm.geometry.buffer(500)

# Distance calculation — nearest neighbor
from shapely.ops import nearest_points
city_center = Point(-122.335, 47.608)
gdf_utm["dist_to_center"] = gdf_utm.to_crs(32610).geometry.distance(
    gpd.GeoSeries([city_center] * len(gdf_utm), crs=4326).to_crs(32610)[0]
)

# Dissolve — merge polygons by attribute
city_outline = gdf_neighborhoods.dissolve(by=None)  # merge all
by_type = gdf.dissolve(by="property_type", aggfunc="median")

# Spatial statistics
gdf["centroid"] = gdf.geometry.centroid
gdf["area_sqkm"] = gdf.to_crs(32610).geometry.area / 1e6
```

### Reading & Writing

```python
# Read
gdf = gpd.read_file("neighborhoods.geojson")
gdf = gpd.read_file("parcels.shp")
gdf = gpd.read_file("data.gpkg")

# Write
gdf.to_file("output.geojson", driver="GeoJSON")
gdf.to_file("output.shp")
gdf.to_file("output.gpkg", driver="GPKG")

# To GeoJSON string (for Plotly)
geojson_str = gdf.to_json()
geojson_dict = json.loads(geojson_str)
```

---

## 5. Spatial Operations & Algorithms

### Spatial Predicates

These define geometric relationships used in spatial joins and filters:

| Predicate | Meaning | Example Use |
|---|---|---|
| `within` | A is inside B | Property within neighborhood |
| `contains` | A contains B (inverse of within) | Neighborhood contains property |
| `intersects` | A and B share any space | Road intersects district |
| `touches` | Share boundary only | Adjacent parcels |
| `overlaps` | Partial overlap of same dimension | Overlapping zones |
| `crosses` | Line crosses polygon | Pipeline crosses city limit |
| `disjoint` | No shared space | Separate regions |

```python
# Find all properties within 1km of downtown
downtown = Point(-122.335, 47.608)
downtown_gdf = gpd.GeoDataFrame(geometry=[downtown.buffer(0.009)], crs=4326)
nearby = gpd.sjoin(gdf_props, downtown_gdf, predicate="within")
```

### Spatial Join (sjoin)

The workhorse of geospatial analysis — attaching attributes from one geometry to another based on spatial relationship.

```python
# Point-in-polygon: assign neighborhood to each property
result = gpd.sjoin(
    left_df=gdf_properties,       # 800 points
    right_df=gdf_neighborhoods,   # 15 polygons
    how="left",                   # keep all properties (even unmatched)
    predicate="within"            # property must be inside neighborhood
)
# Result: each property gains neighborhood_name, neighborhood_id columns
```

**Performance tip**: For large datasets, build a spatial index first:
```python
gdf_neighborhoods.sindex  # RTree index built automatically
# sjoin uses this automatically — O(log n) instead of O(n) lookup
```

### Buffer Analysis

Used for proximity analysis: "What's within X distance of this location?"

```python
# Find neighborhoods within 2km of a proposed store location
store_site = Point(-122.335, 47.608)

# Must project first!
store_gdf = gpd.GeoDataFrame(geometry=[store_site], crs=4326).to_crs(32610)
buffer_2km = store_gdf.geometry.buffer(2000)  # 2000 meters

# Find neighborhoods that overlap with the buffer
neighborhoods_utm = gdf_neighborhoods.to_crs(32610)
coverage = neighborhoods_utm[neighborhoods_utm.geometry.intersects(buffer_2km.iloc[0])]
```

### Centroid & Distance Analysis

```python
# Distance from each property to city center
city_center = Point(-122.335, 47.608)
center_gdf = gpd.GeoDataFrame(geometry=[city_center], crs=4326).to_crs(32610)

props_utm = gdf_properties.to_crs(32610)
props_utm["dist_to_center_m"] = props_utm.geometry.distance(center_gdf.geometry.iloc[0])
props_utm["dist_to_center_km"] = props_utm["dist_to_center_m"] / 1000

# Neighborhood centroids
gdf_neighborhoods["centroid_lat"] = gdf_neighborhoods.geometry.centroid.y
gdf_neighborhoods["centroid_lon"] = gdf_neighborhoods.geometry.centroid.x
```

### Spatial Aggregation (Dissolve)

```python
# Compute stats per neighborhood
neighborhood_stats = (
    joined_gdf
    .groupby("neighborhood_name")
    .agg(
        median_price=("price", "median"),
        avg_price=("price", "mean"),
        count=("price", "count"),
        avg_sqft=("sqft", "mean"),
        price_per_sqft=("price_per_sqft", "median"),
    )
    .reset_index()
)

# Merge back to neighborhood polygons for choropleth
neighborhoods_with_stats = gdf_neighborhoods.merge(
    neighborhood_stats, on="neighborhood_name"
)
```

---

## 6. Visualization Stack

### Folium Maps

Folium wraps Leaflet.js — great for standalone HTML maps.

```python
import folium
from folium.plugins import HeatMap

# Base map
m = folium.Map(
    location=[47.608, -122.335],
    zoom_start=13,
    tiles="CartoDB positron"  # Clean basemap
)

# Choropleth layer
folium.Choropleth(
    geo_data=neighborhoods_geojson,
    data=stats_df,
    columns=["neighborhood_name", "median_price"],
    key_on="feature.properties.name",
    fill_color="YlOrRd",
    fill_opacity=0.7,
    line_opacity=0.2,
    legend_name="Median Price ($)",
    nan_fill_color="gray",
).add_to(m)

# Individual property markers
for _, row in gdf_properties.iterrows():
    folium.CircleMarker(
        location=[row["lat"], row["lon"]],
        radius=5,
        color="#3388ff",
        fill=True,
        popup=folium.Popup(f"${row['price']:,.0f}<br>{row['sqft']:,.0f} sqft", max_width=200),
    ).add_to(m)

# Heatmap layer
heat_data = [[row["lat"], row["lon"], row["price"] / 1e6]
             for _, row in gdf_properties.iterrows()]
HeatMap(heat_data, radius=15, blur=20, max_zoom=13).add_to(m)

m.save("results/neighborhood_map.html")
```

### Plotly Express Geospatial

For Dash integration:

```python
import plotly.express as px

# Choropleth map
fig = px.choropleth_mapbox(
    neighborhoods_df,
    geojson=neighborhoods_geojson,
    locations="neighborhood_name",
    featureidkey="properties.name",
    color="median_price",
    color_continuous_scale="YlOrRd",
    mapbox_style="open-street-map",
    center={"lat": 47.608, "lon": -122.335},
    zoom=12,
    opacity=0.7,
    hover_data=["count", "avg_sqft", "price_per_sqft"],
)

# Scatter map overlay
scatter = px.scatter_mapbox(
    properties_df,
    lat="lat",
    lon="lon",
    color="price",
    size="sqft",
    color_continuous_scale="Viridis",
    hover_data=["property_type", "bedrooms", "bathrooms"],
)

# Combine layers
fig.add_trace(scatter.data[0])
fig.update_layout(height=600, margin={"r": 0, "t": 0, "l": 0, "b": 0})
```

### Plotly Dash Architecture

```python
from dash import Dash, dcc, html, Input, Output, callback
import dash_bootstrap_components as dbc

app = Dash(__name__, external_stylesheets=[dbc.themes.BOOTSTRAP])

# Layout: sidebar + main content
app.layout = dbc.Container([
    dbc.Row([
        # Sidebar filters
        dbc.Col([
            dcc.RangeSlider(id="price-filter", ...),
            dcc.Checklist(id="type-filter", ...),
        ], width=3),
        # Main content
        dbc.Col([
            dcc.Graph(id="main-map"),
            dcc.Graph(id="price-histogram"),
        ], width=9),
    ])
], fluid=True)

# Reactive callback
@callback(
    Output("main-map", "figure"),
    Input("price-filter", "value"),
    Input("type-filter", "value"),
)
def update_map(price_range, property_types):
    filtered = df[
        (df["price"] >= price_range[0]) &
        (df["price"] <= price_range[1]) &
        (df["property_type"].isin(property_types))
    ]
    return build_map_figure(filtered)
```

---

## 7. Statistical Spatial Analysis

### Price Per Square Foot

Key metric in real estate — normalizes price for fair neighborhood comparison.

```python
df["price_per_sqft"] = df["price"] / df["sqft"]

# Neighborhood comparison
neighborhood_ppsf = (
    df.groupby("neighborhood_name")["price_per_sqft"]
    .agg(["median", "mean", "std"])
    .sort_values("median", ascending=False)
)
```

### Distance-Price Gradient

Classic urban economics: prices decrease with distance from city center.

```python
import numpy as np
from scipy import stats

# Log-linear model: log(price) ~ distance
log_price = np.log(df["price"])
dist_km = df["dist_to_center_km"]

slope, intercept, r, p, se = stats.linregress(dist_km, log_price)
print(f"Price decreases {(1 - np.exp(slope)) * 100:.1f}% per km from center")
print(f"R² = {r**2:.3f}")
```

### Moran's I (Spatial Autocorrelation)

Measures whether similar values cluster spatially (positive = cluster, negative = dispersed, 0 = random).

```python
# Conceptual implementation
# (pysal library provides full implementation)
# Moran's I ∈ [-1, 1]
# > 0: Similar prices cluster together (neighborhoods)
# < 0: High prices surrounded by low prices (checkerboard)
# ≈ 0: Random spatial distribution

# In practice with pysal:
# from esda.moran import Moran
# w = weights.Distance.from_dataframe(gdf, threshold=2000)
# mi = Moran(gdf["price"], w)
# print(f"Moran's I: {mi.I:.3f}, p-value: {mi.p_sim:.3f}")
```

### K-Means Spatial Clustering

Group properties into price/location clusters:

```python
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler

features = df[["lat", "lon", "price", "sqft"]].copy()
scaler = StandardScaler()
features_scaled = scaler.fit_transform(features)

kmeans = KMeans(n_clusters=5, random_state=42, n_init=10)
df["cluster"] = kmeans.fit_predict(features_scaled)

# Interpret clusters
cluster_summary = df.groupby("cluster").agg({
    "price": "median",
    "sqft": "median",
    "lat": "mean",
    "lon": "mean",
    "cluster": "count"
}).rename(columns={"cluster": "count"})
```

---

## 8. Real Estate Use Case Patterns

### Location Scoring

Score each property based on proximity to amenities:

```python
def location_score(lat, lon, amenities_gdf, weights):
    """Score a location based on weighted proximity to amenities."""
    point = Point(lon, lat)
    point_gdf = gpd.GeoDataFrame(geometry=[point], crs=4326).to_crs(32610)

    score = 0
    for amenity_type, weight in weights.items():
        amenity_subset = amenities_gdf[amenities_gdf["type"] == amenity_type].to_crs(32610)
        if len(amenity_subset) > 0:
            min_dist = amenity_subset.geometry.distance(point_gdf.geometry.iloc[0]).min()
            # Closer = higher score (inverse distance)
            score += weight * (1 / (1 + min_dist / 1000))

    return score

# Usage
weights = {"park": 0.3, "transit_stop": 0.4, "grocery": 0.3}
df["location_score"] = df.apply(
    lambda row: location_score(row["lat"], row["lon"], amenities, weights),
    axis=1
)
```

### Comparable Sales (Comps)

Find similar properties to estimate value:

```python
def find_comps(target_property, all_properties, n=5, radius_km=1.5):
    """Find n most similar properties within radius_km."""
    target_point = Point(target_property["lon"], target_property["lat"])

    # Filter by proximity
    all_gdf = gpd.GeoDataFrame(
        all_properties,
        geometry=gpd.points_from_xy(all_properties["lon"], all_properties["lat"]),
        crs=4326
    ).to_crs(32610)

    target_utm = gpd.GeoDataFrame(
        geometry=[target_point], crs=4326
    ).to_crs(32610).geometry.iloc[0]

    all_gdf["dist_m"] = all_gdf.geometry.distance(target_utm)
    nearby = all_gdf[all_gdf["dist_m"] <= radius_km * 1000].copy()

    # Score similarity
    nearby["sqft_diff"] = abs(nearby["sqft"] - target_property["sqft"])
    nearby["bed_match"] = (nearby["bedrooms"] == target_property["bedrooms"]).astype(int)
    nearby["type_match"] = (nearby["property_type"] == target_property["property_type"]).astype(int)

    nearby["similarity"] = (
        -nearby["sqft_diff"] / nearby["sqft_diff"].max()  # normalize
        + nearby["bed_match"] * 0.3
        + nearby["type_match"] * 0.4
        - nearby["dist_m"] / (radius_km * 1000) * 0.3
    )

    return nearby.nlargest(n, "similarity")[["address", "price", "sqft", "bedrooms", "dist_m"]]
```

### Trade Area Analysis

Determine a business's natural trade area:

```python
def compute_trade_area(store_location, customer_locations, percentile=80):
    """Compute the convex hull of the top-percentile customer locations."""
    store = gpd.GeoDataFrame(geometry=[store_location], crs=4326).to_crs(32610)
    customers = gpd.GeoDataFrame(
        geometry=gpd.points_from_xy(
            customer_locations["lon"], customer_locations["lat"]
        ), crs=4326
    ).to_crs(32610)

    # Distance from store to each customer
    customers["dist"] = customers.geometry.distance(store.geometry.iloc[0])

    # Take top percentile (closest customers = core trade area)
    threshold = customers["dist"].quantile(percentile / 100)
    core_customers = customers[customers["dist"] <= threshold]

    # Trade area = convex hull of core customers
    trade_area = core_customers.unary_union.convex_hull
    return trade_area
```

---

## 9. Interview Questions & Answers

### Conceptual Questions

**Q1: What is a CRS and why does it matter for distance calculations?**

A Coordinate Reference System defines how 2D coordinates map to locations on the 3D Earth. Geographic CRS (like WGS84/EPSG:4326) use degrees as units — but degrees represent different physical distances at different latitudes (a degree of longitude is ~111km at the equator but ~55km at 60°N). For accurate distance/area calculations, you must project to a CRS with meter units (e.g., UTM) that minimizes distortion for your region.

**Q2: What is a spatial join and when would you use it?**

A spatial join combines two GeoDataFrames based on their geometric relationship (within, intersects, etc.) rather than a shared key. Classic use case: you have 1,000 point locations and 50 polygon regions — a spatial join assigns each point to its containing region, enabling you to aggregate points by region or attach regional attributes to points.

**Q3: Explain Moran's I in plain language.**

Moran's I measures whether similar values tend to be geographically near each other. A value near +1 means similar values cluster together (hot spots and cold spots). Near -1 means high values are surrounded by low values (checkerboard). Near 0 means spatial randomness. In real estate, high Moran's I on price confirms that neighborhood matters — nearby properties have similar prices.

**Q4: What's the difference between a choropleth map and a heatmap?**

A choropleth colors predefined geographic units (countries, states, neighborhoods) based on a variable — great for comparing regions but depends on existing boundaries. A heatmap uses kernel density estimation on point data to show concentration — it's boundary-free and better for showing where events cluster without imposing administrative divisions.

**Q5: How would you handle coordinate data with mixed CRS?**

First, identify the CRS of each dataset (check metadata, column names, value ranges — WGS84 lat values are -90 to 90, not millions). Then use `gdf.to_crs(target_crs)` to reproject all layers to a common CRS before any spatial operations. Never mix CRS — it produces silent incorrect results.

### Technical/Coding Questions

**Q6: How do you efficiently do point-in-polygon queries on 1 million points?**

GeoPandas uses an R-tree spatial index automatically in `sjoin`. For even larger datasets: (1) Use PostGIS — spatial databases have optimized spatial indexes. (2) Use H3 hexagonal indexing to bin points to hex cells, then check which hex cells overlap the polygon. (3) Pre-filter with bounding box before exact polygon test.

**Q7: How do you create a GeoDataFrame from a CSV file with lat/lon columns?**

```python
import pandas as pd
import geopandas as gpd

df = pd.read_csv("data.csv")  # columns: lat, lon, ...
gdf = gpd.GeoDataFrame(
    df,
    geometry=gpd.points_from_xy(df["lon"], df["lat"]),  # note: x=lon, y=lat
    crs="EPSG:4326"
)
```

**Q8: How do you calculate the area of a polygon in square kilometers?**

```python
# Must project to a metric CRS first
gdf_projected = gdf.to_crs(epsg=32610)  # UTM Zone 10N (meters)
gdf_projected["area_sqkm"] = gdf_projected.geometry.area / 1_000_000
```

**Q9: Describe how you'd build a store location optimizer.**

1. Define candidate locations (grid of points or potential sites)
2. For each candidate, compute: (a) population within trade area (spatial join with census blocks), (b) proximity to competitors (min distance to existing stores), (c) accessibility score (near transit, parking)
3. Build a weighted scoring function
4. Rank candidates and visualize on map
5. Validate with A/B testing or holdout stores

**Q10: What are common pitfalls in geospatial analysis?**

1. **CRS mismatch** — silently wrong results when mixing projections
2. **Slivers** — tiny polygon artifacts from boundary alignment errors
3. **Topology errors** — self-intersecting polygons that break spatial operations
4. **Modifiable Areal Unit Problem (MAUP)** — results change based on how you draw boundaries
5. **Ecological fallacy** — assuming area-level statistics apply to individuals
6. **Edge effects** — boundaries artificially cut off spatial relationships
7. **Degree vs. meter confusion** — buffers/distances in wrong units

---

## 10. Further Reading

### Documentation
- [GeoPandas Documentation](https://geopandas.org/en/stable/docs.html)
- [Shapely User Manual](https://shapely.readthedocs.io/en/stable/manual.html)
- [Plotly Mapbox Maps](https://plotly.com/python/mapbox-layers/)
- [Folium Documentation](https://python-visualization.github.io/folium/)
- [Plotly Dash](https://dash.plotly.com/)

### Books
- *Geographic Data Science with Python* — Rey, Arribas-Bel, Wolf (free online)
- *Python for Geospatial Data Analysis* — Bonny McClain
- *Spatial Data Science* — Bivand, Pebesma, Gómez-Rubio

### Datasets for Practice
- **US Census TIGER/Line** — Administrative boundaries, roads, demographics
- **OpenStreetMap** — POIs, roads, land use (via `osmnx`)
- **Zillow Research** — Real housing market data
- **USGS** — Elevation, satellite imagery
- **NYC Open Data** — Rich urban dataset with many geospatial files

### Key Libraries Not Covered Here
- `osmnx` — Download street networks and POIs from OpenStreetMap
- `rasterio` — Raster data processing (satellite imagery)
- `pysal` — Spatial statistics (Moran's I, spatial regression)
- `h3` — Uber's hexagonal hierarchical spatial index
- `keplergl` — GPU-accelerated geospatial visualization
- `contextily` — Add basemap tiles to matplotlib/GeoPandas plots
