"""
Data utilities for geospatial analysis.
"""
import pandas as pd
import geopandas as gpd
from shapely.geometry import Point
from pathlib import Path


def load_us_cities(filepath: str = "data/us_cities.csv") -> gpd.GeoDataFrame:
    """
    Load US cities CSV and convert to GeoDataFrame.
    
    Args:
        filepath: Path to CSV file with lat, lon, and city metadata
        
    Returns:
        GeoDataFrame with Point geometries
    """
    df = pd.read_csv(filepath)
    
    # Create geometry from lat/lon
    geometry = [Point(lon, lat) for lon, lat in zip(df['longitude'], df['latitude'])]
    gdf = gpd.GeoDataFrame(df, geometry=geometry, crs="EPSG:4326")
    
    return gdf


def load_us_states(filepath: str = "data/us_states.geojson") -> gpd.GeoDataFrame:
    """
    Load US states GeoJSON boundary data.
    
    Args:
        filepath: Path to GeoJSON file
        
    Returns:
        GeoDataFrame with state boundaries
    """
    gdf = gpd.read_file(filepath)
    return gdf


def calculate_distance_matrix(gdf: gpd.GeoDataFrame) -> pd.DataFrame:
    """
    Calculate pairwise distances between all points.
    
    Args:
        gdf: GeoDataFrame with Point geometries
        
    Returns:
        DataFrame with distances in kilometers
    """
    # Reproject to equirectangular for approximate distance calculations
    gdf_proj = gdf.to_crs(epsg=3857)
    
    n = len(gdf_proj)
    distances = []
    
    for i in range(n):
        for j in range(i + 1, n):
            dist_km = gdf_proj.geometry.iloc[i].distance(gdf_proj.geometry.iloc[j]) / 1000
            distances.append({
                'from': gdf_proj.name.iloc[i] if 'name' in gdf_proj.columns else i,
                'to': gdf_proj.name.iloc[j] if 'name' in gdf_proj.columns else j,
                'distance_km': dist_km
            })
    
    return pd.DataFrame(distances)


def spatial_join_points_to_polygons(
    points_gdf: gpd.GeoDataFrame, 
    polygons_gdf: gpd.GeoDataFrame
) -> gpd.GeoDataFrame:
    """
    Join point data to polygon boundaries (e.g., assign cities to states).
    
    Args:
        points_gdf: Points to join
        polygons_gdf: Polygons to join into
        
    Returns:
        GeoDataFrame with points enriched by polygon attributes
    """
    return gpd.sjoin(points_gdf, polygons_gdf, how="left", predicate="within")


def create_buffer(gdf: gpd.GeoDataFrame, buffer_km: float) -> gpd.GeoDataFrame:
    """
    Create buffer zones around geometries.
    
    Args:
        gdf: Input GeoDataFrame
        buffer_km: Buffer radius in kilometers
        
    Returns:
        GeoDataFrame with buffered geometries
    """
    # Convert buffer distance from km to meters
    buffer_m = buffer_km * 1000
    
    # Reproject to equal-area CRS for accurate buffer
    gdf_aea = gdf.to_crs(epsg="ESRI:54009")  # World Mollweide
    
    return gdf_aea.buffer(buffer_m)


def aggregate_by_region(
    gdf: gpd.GeoDataFrame, 
    regions_gdf: gpd.GeoDataFrame,
    agg_column: str = "population",
    agg_func: str = "sum"
) -> gpd.GeoDataFrame:
    """
    Aggregate point data by regional polygons.
    
    Args:
        gdf: Point GeoDataFrame with data to aggregate
        regions_gdf: Polygon GeoDataFrame for regions
        agg_column: Column to aggregate
        agg_func: Aggregation function ('sum', 'mean', 'count')
        
    Returns:
        Regions GeoDataFrame with aggregated values
    """
    # Spatial join points to regions
    joined = gpd.sjoin(gdf, regions_gdf, how="left", predicate="within")
    
    # Aggregate by region
    if agg_func == "sum":
        aggregated = joined.groupby(joined.index_right).agg({agg_column: "sum"})
    elif agg_func == "mean":
        aggregated = joined.groupby(joined.index_right).agg({agg_column: "mean"})
    elif agg_func == "count":
        aggregated = joined.groupby(joined.index_right).agg({agg_column: "count"})
    
    # Merge back to regions
    regions_with_data = regions_gdf.merge(aggregated, left_index=True, right_index=True, how="left")
    
    return regions_with_data


def calculate_accessibility_score(
    gdf: gpd.GeoDataFrame,
    facilities_gdf: gpd.GeoDataFrame,
    max_travel_time_min: int = 30
) -> gpd.GeoDataFrame:
    """
    Calculate accessibility score based on proximity to facilities.
    
    Args:
        gdf: GeoDataFrame of locations to score
        facilities_gdf: GeoDataFrame of facility locations
        max_travel_time_min: Maximum acceptable travel time in minutes
        
    Returns:
        GeoDataFrame with accessibility scores
    """
    gdf_proj = gdf.to_crs(epsg=3857)
    facilities_proj = facilities_gdf.to_crs(epsg=3857)
    
    scores = []
    for idx, row in gdf_proj.iterrows():
        distances = facilities_proj.geometry.distance(row.geometry) / 1000  # km
        min_dist = distances.min()
        
        # Score: 100 if within max_travel_time, decreasing with distance
        score = max(0, 100 - (min_dist / max_travel_time_min * 100))
        scores.append(score)
    
    gdf['accessibility_score'] = scores
    return gdf


if __name__ == "__main__":
    # Example usage
    print("Geospatial data utilities loaded.")
    print("Available functions:")
    print("  - load_us_cities(): Load and geocode US cities")
    print("  - load_us_states(): Load state boundaries")
    print("  - calculate_distance_matrix(): Compute pairwise distances")
    print("  - spatial_join_points_to_polygons(): Join points to polygons")
    print("  - create_buffer(): Create buffer zones")
    print("  - aggregate_by_region(): Aggregate data by region")
    print("  - calculate_accessibility_score(): Calculate accessibility metrics")
