import rasterio

path = "data/raw/minna_dem.tif"

with rasterio.open(path) as src:
    print("Width x height:", src.width, "x", src.height)
    print("Bands:", src.count)
    print("Data type:", src.dtypes)
    print("CRS:", src.crs)
    print("Pixel size:", src.res)
    print("Bounds:", src.bounds)
    print("Nodata:", src.nodata)
    print("Transform:")
    print(src.transform)

    res_x, res_y = src.res
    width_span = src.width * res_x
    right_left = src.bounds.right - src.bounds.left
    height_span = src.height * res_y
    top_bottom = src.bounds.top - src.bounds.bottom
    print("Width x resolution:", round(width_span, 6))
    print("Right minus left:  ", round(right_left, 6))
    print("Height x resolution:", round(height_span, 6))
    print("Top minus bottom:   ", round(top_bottom, 6))
    print("Width check agrees:", abs(width_span - right_left) < 1e-6)
    print("Height check agrees:", abs(height_span - top_bottom) < 1e-6)

    elevation = src.read(1, masked=True)
    print("Smallest:", round(float(elevation.min()), 1), "m")
    print("Largest:", round(float(elevation.max()), 1), "m")
    print("Mean:", round(float(elevation.mean()), 1), "m")
    print("Nodata cells:", int(elevation.mask.sum()))