import os

import planetary_computer
import pystac_client
import rasterio
from rasterio.warp import transform_bounds
from rasterio.windows import Window

pick = 0  # 0 = the clearest scene in the list

catalog = pystac_client.Client.open(
    "https://planetarycomputer.microsoft.com/api/stac/v1",
    modifier=planetary_computer.sign_inplace,
)
search = catalog.search(
    collections=["landsat-c2-l2"],
    intersects={"type": "Point", "coordinates": [6.55, 9.59]},
    datetime="2025-12-01/2026-02-28",
    query={"eo:cloud_cover": {"lt": 10}},
)
items = [
    i for i in search.items() if i.properties["platform"] in ("landsat-8", "landsat-9")
]
items.sort(key=lambda i: i.properties["eo:cloud_cover"])

if not items:
    print("No scene found. Try a wider date range or a higher cloud cover limit.")
    raise SystemExit

for n, item in enumerate(items):
    cloud = round(item.properties["eo:cloud_cover"], 1)
    print(n, item.id, item.properties["datetime"][:10], cloud, "% cloud")

item = items[pick]
print("Using:", item.id)

os.makedirs("data/raw/landsat_minna", exist_ok=True)
for asset_key, band in [("red", "B4"), ("nir08", "B5")]:
    with rasterio.open(item.assets[asset_key].href) as src:
        minx, miny, maxx, maxy = transform_bounds(
            "EPSG:4326", src.crs, 6.50, 9.54, 6.62, 9.66
        )
        row_a, col_a = src.index(minx, maxy)
        row_b, col_b = src.index(maxx, miny)
        window = Window(col_a, row_a, col_b - col_a, row_b - row_a)
        data = src.read(1, window=window)
        profile = src.profile
        profile.update(
            driver="GTiff",
            tiled=False,
            height=data.shape[0],
            width=data.shape[1],
            transform=src.window_transform(window),
        )
        profile.pop("blockxsize", None)
        profile.pop("blockysize", None)
    out = "data/raw/landsat_minna/" + item.id + "_SR_" + band + ".TIF"
    with rasterio.open(out, "w", **profile) as dst:
        dst.write(data, 1)
    print("Saved", out)