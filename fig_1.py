import geopandas as gpd
import matplotlib.pyplot as plt

# Load shapefile
shapefile_path = r"C:\Users\study\OneDrive\Desktop\RESEARCH\DATA\MAP\India_State_Boundary.shp"
india = gpd.read_file(shapefile_path)
india = india.to_crs(epsg=4326)

# City data: short names and coordinates
cities = {
    "DEL": (28.6139, 77.2090),  # Delhi
    "MUM": (19.0760, 72.8777),  # Mumbai
    "CHE": (13.0827, 80.2707),  # Chennai
    "BLR": (12.9716, 77.5946),  # Bangalore
    "JOD": (26.2389, 73.0243),  # Jodhpur
    "COK": (9.9312, 76.2673),   # Kochi
    "KOL": (22.5726, 88.3639),  # Kolkata
    "NAG": (21.1458, 79.0882),  # Nagpur
    
}

# Classifications with colors
coastal = ["MUM", "CHE", "COK", "KOL"]
inland = ["DEL", "BLR", "NAG", "AMD", "JOD"]

colors = {
    "coastal": "blue",
    "inland": "green",
}

# Plot the map
fig, ax = plt.subplots(figsize=(12, 14))  # Bigger size for clarity
india.boundary.plot(ax=ax, color='black', linewidth=0.8)

# Plot each category
for city, (lat, lon) in cities.items():
    if city in coastal:
        ax.scatter(lon, lat, color=colors["coastal"], label="Coastal" if "Coastal" not in ax.get_legend_handles_labels()[1] else "")
    elif city in inland:
        ax.scatter(lon, lat, color=colors["inland"], label="Inland" if "Inland" not in ax.get_legend_handles_labels()[1] else "")
    elif city in foothill:
        ax.scatter(lon, lat, color=colors["foothill"], label="Foothill" if "Foothill" not in ax.get_legend_handles_labels()[1] else "")
    
    ax.text(lon + 0.3, lat + 0.3, city, fontsize=9, color='black')

# Axis labels and ticks
plt.xlabel("Longitude (°E)")
plt.ylabel("Latitude (°N)")
plt.xticks(range(65, 95, 5))
plt.yticks(range(5, 40, 5))

# Add legend outside the map
plt.legend(title="City Category", loc='upper left', bbox_to_anchor=(1.02, 1.0))

plt.tight_layout()
plt.show()
