import geopandas as gpd
import numpy as np
import rasterio
from rasterio.mask import mask

with rasterio.open("data/raw/minna_dem.tif") as src:
    grid = gpd.read_file(
        "data/processed/school_grid_counts.gpkg", layer="school_grid"
    ).to_crs(src.crs)
    means = []
    for geom in grid.geometry:
        cells, _ = mask(src, [geom], crop=True, filled=False)
        means.append(float(cells.mean()))

grid["mean_elevation_m"] = np.round(means, 1)
table = grid[["cell_id", "school_count", "mean_elevation_m"]]
table.to_csv("month-03/week-12/my_zonal.csv", index=False)

print(table.sort_values("mean_elevation_m").to_string(index=False))
print("Cells:", len(table))
with_school = table[table["school_count"] > 0]["mean_elevation_m"].mean()
without_school = table[table["school_count"] == 0]["mean_elevation_m"].mean()
print("Mean elevation of cells with schools:", round(with_school, 1), "m")
print("Mean elevation of cells without schools:", round(without_school, 1), "m")
print("Saved month-03/week-12/my_zonal.csv")