import glob
import os

import geopandas as gpd
import numpy as np
import rasterio
from rasterio.windows import Window

folder = "data/raw/landsat_minna/"  # teaching fallback: "data/raw/landsat/"
crop_to_ward = True  # teaching fallback: False

red_path = glob.glob(folder + "*_SR_B4.TIF")[0]
nir_path = red_path.replace("_SR_B4.TIF", "_SR_B5.TIF")
scene = os.path.basename(red_path).replace("_SR_B4.TIF", "")
print("Scene:", scene)
print("Acquired:", scene.split("_")[3])

with rasterio.open(red_path) as src:
    profile = src.profile
    window = None
    if crop_to_ward:
        path = "processed/study_area_32632.gpkg"
        layers = gpd.list_layers(path)
        ward = gpd.read_file(path, layer=layers["name"].iloc[0]).to_crs(src.crs)
        minx, miny, maxx, maxy = ward.total_bounds
        row_a, col_a = src.index(minx - 1000, maxy + 1000)
        row_b, col_b = src.index(maxx + 1000, miny - 1000)
        window = Window(col_a, row_a, col_b - col_a, row_b - row_a)
    red_raw = src.read(1, window=window).astype("float32")
    transform = src.window_transform(window) if window else src.transform

with rasterio.open(nir_path) as src:
    nir_raw = src.read(1, window=window).astype("float32")

print("Area read:", red_raw.shape[1], "x", red_raw.shape[0], "pixels")

valid = (red_raw > 0) & (nir_raw > 0)
red = red_raw * 0.0000275 - 0.2
nir = nir_raw * 0.0000275 - 0.2

ndvi = np.full(red.shape, -9999, dtype="float32")
total = nir + red
ok = valid & (total != 0)
ndvi[ok] = (nir[ok] - red[ok]) / total[ok]
print("NDVI range:", round(float(ndvi[ok].min()), 3), "to", round(float(ndvi[ok].max()), 3))
print("Mean NDVI:", round(float(ndvi[ok].mean()), 3))

profile.update(
    dtype="float32",
    nodata=-9999,
    count=1,
    height=ndvi.shape[0],
    width=ndvi.shape[1],
    transform=transform,
)
with rasterio.open("data/processed/my_ndvi.tif", "w", **profile) as dst:
    dst.write(ndvi, 1)
print("Saved data/processed/my_ndvi.tif")