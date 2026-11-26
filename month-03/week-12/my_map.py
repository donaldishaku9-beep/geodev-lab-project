import geopandas as gpd
import matplotlib.pyplot as plt
import rasterio
from rasterio.plot import plotting_extent

show_ward = True  # teaching fallback: False

with rasterio.open("data/processed/my_ndvi.tif") as src:
    ndvi = src.read(1, masked=True)
    extent = plotting_extent(src)
    crs = src.crs

fig, ax = plt.subplots(figsize=(8, 8))
image = ax.imshow(ndvi, cmap="RdYlGn", vmin=-0.2, vmax=0.9, extent=extent)
fig.colorbar(image, ax=ax, label="NDVI", shrink=0.8)

if show_ward:
    path = "processed/study_area_32632.gpkg"
    layers = gpd.list_layers(path)
    ward = gpd.read_file(path, layer=layers["name"].iloc[0]).to_crs(crs)
    ward.boundary.plot(ax=ax, color="black", linewidth=1.5)

ax.set_title("Vegetation index (NDVI), Tudun Wada South ward, Minna")
ax.set_xlabel("Easting (m)")
ax.set_ylabel("Northing (m)")
fig.savefig("month-03/week-12/my_map.png", dpi=150, bbox_inches="tight")
print("Saved month-03/week-12/my_map.png")