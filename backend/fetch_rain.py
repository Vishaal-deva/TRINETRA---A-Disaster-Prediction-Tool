import ee
from gee_client import init_ee


def mean_rain_mm(start, end, box):
    init_ee()
    region = ee.Geometry.Rectangle(box)
    total = (
        ee.ImageCollection("UCSB-CHG/CHIRPS/DAILY")
        .filterDate(start, end)
        .select("precipitation")
        .sum()
    )
    result = total.reduceRegion(
        reducer=ee.Reducer.mean(),
        geometry=region,
        scale=5566,
        maxPixels=1e9,
    ).getInfo()
    return result.get("precipitation")


if __name__ == "__main__":
    mm = mean_rain_mm("2018-08-14", "2018-08-21", [75.3, 11.7, 78.0, 12.9])
    print(f"Mean rainfall: {mm:.1f} mm" if mm is not None else "No data returned")