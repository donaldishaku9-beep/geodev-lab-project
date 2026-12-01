"""Reproject every GeoPackage in a folder to one working CRS and report on it.

Run from the root of your repository:
    uv run month-03/week-13/my_batch.py
"""
import logging
import time
from pathlib import Path

import geopandas as gpd
import pandas as pd

INPUT_FOLDER = Path("data/raw/my_layers")
OUTPUT_FOLDER = Path("data/processed/layers_32632")
SUMMARY_FILE = Path("month-03/week-13/my_batch_summary.csv")
LOG_FILE = Path("month-03/week-13/my_batch_run.log")
WORKING_CRS = "EPSG:32632"
OVERWRITE = False

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
    handlers=[logging.FileHandler(LOG_FILE), logging.StreamHandler()],
)
logging.getLogger("pyogrio").setLevel(logging.WARNING)


def load_layer(path):
    """Read the first layer of a GeoPackage."""
    layers = gpd.list_layers(path)
    return gpd.read_file(path, layer=layers["name"].iloc[0])


def reproject_layer(layer):
    """Return the layer in the working CRS, refusing to guess a missing CRS."""
    if layer.crs is None:
        raise ValueError("layer has no CRS, so it cannot be reprojected safely")
    return layer.to_crs(WORKING_CRS)


def process_one(path):
    """Reproject one file and return a dictionary describing what happened."""
    out_path = OUTPUT_FOLDER / f"{path.stem}.gpkg"
    if out_path.exists() and not OVERWRITE:
        logging.info("Skipping %s, output already exists", path.name)
        return {"file": path.name, "status": "skipped", "rows": None,
                "crs_before": None, "invalid": None, "note": ""}
    layer = load_layer(path)
    crs_before = str(layer.crs)
    invalid = int((~layer.is_valid).sum())
    result = reproject_layer(layer)
    result.to_file(out_path, layer=path.stem, driver="GPKG")
    logging.info(
        "Converted %s: %d rows, %s to %s, %d invalid",
        path.name, len(layer), crs_before, WORKING_CRS, invalid,
    )
    return {"file": path.name, "status": "done", "rows": len(layer),
            "crs_before": crs_before, "invalid": invalid, "note": ""}


def main():
    start = time.perf_counter()
    OUTPUT_FOLDER.mkdir(parents=True, exist_ok=True)
    results = []
    for path in sorted(INPUT_FOLDER.glob("*.gpkg")):
        try:
            results.append(process_one(path))
        except Exception as error:
            logging.error("Failed on %s: %s", path.name, error)
            results.append({"file": path.name, "status": "failed", "rows": None,
                            "crs_before": None, "invalid": None,
                            "note": str(error)[:120]})
    summary = pd.DataFrame(results)
    summary["rows"] = summary["rows"].astype("Int64")
    summary["invalid"] = summary["invalid"].astype("Int64")
    summary.to_csv(SUMMARY_FILE, index=False)

    elapsed = time.perf_counter() - start
    logging.info("Finished %d files in %.1f seconds", len(results), elapsed)
    print(summary[["file", "status", "rows", "crs_before", "invalid"]])


if __name__ == "__main__":
    main()