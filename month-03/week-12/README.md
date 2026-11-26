# Week 12: Rasters with Rasterio

## What this folder contains
- [inspect_raster.py](./inspect_raster.py), [read_values.py](./read_values.py), [pixel_coords.py](./pixel_coords.py), [sample_points.py](./sample_points.py), [ndvi.py](./ndvi.py), [plot_raster.py](./plot_raster.py), [clip_raster.py](./clip_raster.py), [zonal_stats.py](./zonal_stats.py), [reproject_raster.py](./reproject_raster.py): the nine guided scripts
- [ndvi_map.png](./ndvi_map.png): NDVI of the teaching scene
- [get_landsat.py](./get_landsat.py): downloads the red and NIR bands of my Minna scene from the Planetary Computer, cropped to a window around my ward
- [my_inspect.py](./my_inspect.py): inspects my Minna DEM
- [my_index.py](./my_index.py): computes NDVI from my Landsat scene and saves it to data/processed
- [my_zonal.py](./my_zonal.py): mean elevation per 1 km grid cell, saved as [my_zonal.csv](./my_zonal.csv)
- [my_map.py](./my_map.py): plots my NDVI with my ward outline as [my_map.png](./my_map.png)

## How to run it
From the repo root, run for example `uv run month-03/week-12/my_index.py`. The rasters are not in the repo. [data-notes.md](../../data-notes.md) says where each one came from.

## What I found
My DEM is Copernicus GLO-30 from OpenTopography. It is 720 x 720 cells in EPSG:4326. Width times resolution matched right minus left, and height times resolution matched top minus bottom. Elevation runs from 181.9 m to 465.7 m with a mean of 262.2 m. The file declares no nodata value and has no empty cells.

My Landsat scene is LC08_L2SP_189053_20260106_02_T1, Landsat 8, acquired on 6 January 2026, with 0.0% scene cloud cover. I read a 223 x 273 pixel window around my ward. NDVI there runs from -0.127 to 0.743 with a mean of 0.239. That is mostly bare soil, roofs and sparse vegetation, which fits a built-up ward in the dry season. The greener patches are in the south-east of my map.

I split my ward into 27 grid cells of 1 km. Their mean elevation runs from 212.8 m to 266.2 m. Cells with schools average 248.2 m and cells without average 235.4 m, a difference of 12.8 m. That suggests schools sit slightly higher on average, but it is only 27 cells and I did not test why.

## Limitation of my method
My scene is from the Harmattan season, so dust haze can change reflectance and shift NDVI even though cloud cover is 0.0%. I did not mask cloud with QA_PIXEL. My mean NDVI covers a window around the ward, not the ward alone. Copernicus GLO-30 is a surface model, so it includes buildings and trees. My elevation by cell is a mean over a 1 km square, which hides small hills inside a cell.

## What went wrong and how I fixed it
USGS EarthExplorer was offline for maintenance, and then it would not give me the SRTM DEM or a Landsat scene. I got the DEM from OpenTopography. For Landsat I wrote get_landsat.py to download the same Collection 2 Level-2 bands from the Planetary Computer.