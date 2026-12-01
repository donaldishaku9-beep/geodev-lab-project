# Week 13: Batch processing and automation

## What this folder contains
- [paths_demo.py](./paths_demo.py): lists the CSV files in a folder with pathlib and shows each name, stem and suffix
- [batch_convert.py](./batch_convert.py): converts every LGA facility CSV into a GeoPackage of points, with logging and error handling
- [batch_summary.csv](./batch_summary.csv) and [batch_run.log](./batch_run.log): what batch_convert.py did
- [my_batch.py](./my_batch.py): reprojects every GeoPackage in a folder of my own layers to EPSG:32632 and reports its CRS, row count and invalid geometries
- [my_batch_summary.csv](./my_batch_summary.csv) and [my_batch_run.log](./my_batch_run.log): what my_batch.py did

## How to run it
From the repo root, run `uv run month-03/week-13/my_batch.py`. The input is the folder `data/raw/my_layers`, which holds copies of my Month 1 layers. To use another folder, change the settings block at the top of the script.

## What I found
batch_convert.py converted five of the six LGA files on its first run. egbeda.csv failed with "missing columns: ['latitude', 'longitude']" because it uses the headings facility, lat and lon. I fixed this in code with `rename`, so the raw file stays exactly as it was supplied. On the next run Egbeda converted with 15 points and the other five were skipped, because their outputs already existed.

my_batch.py reprojected my three layers to EPSG:32632. My highway layer came in as EPSG:4326 (869 rows) and was reprojected. My schools layer (47 rows) and my ward (1 row) were already in EPSG:32632. None of them had invalid geometries.

## What broke and what the log said
I put an empty file, broken_layer.gpkg, in my input folder on purpose. The script logged: "ERROR Failed on broken_layer.gpkg: 'data\raw\my_layers\broken_layer.gpkg' not recognized as being in a supported file format." The summary shows it as failed, and the other three layers still converted. Running the script again skipped the three finished files, so it is safe to run twice. my_batch.py also raises a ValueError if a layer has no CRS, because guessing a CRS would put the layer in the wrong place.

## What went wrong and how I fixed it
My first summary showed skipped for the finished files, so I ran it once with OVERWRITE = True and set it back to False.