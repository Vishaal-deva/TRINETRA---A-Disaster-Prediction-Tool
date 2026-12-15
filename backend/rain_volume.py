import math
from fetch_rain import mean_rain_mm

BOX = [75.3, 11.7, 78.0, 12.9]  # west, south, east, north


def box_area_m2(box):
    w, s, e, n = box
    lat_mid = math.radians((s + n) / 2)
    width_m = (e - w) * 111320 * math.cos(lat_mid)
    height_m = (n - s) * 110574
    return width_m * height_m


def rain_volume_m3(depth_mm, area_m2, runoff_coeff):
    return (depth_mm / 1000.0) * area_m2 * runoff_coeff


if __name__ == "__main__":
    depth = mean_rain_mm("2018-08-14", "2018-08-21", BOX)
    area = box_area_m2(BOX)
    print(f"Rain depth : {depth:.1f} mm")
    print(f"Box area   : {area / 1e6:,.0f} km2")
    for c in (0.3, 0.4, 0.6):
        v = rain_volume_m3(depth, area, c)
        print(f"Runoff {c}: {v / 1e9:.2f} billion m3 ({v / 2.832e7:.1f} TMC)")