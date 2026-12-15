"""
Sample SRTM (30 m) elevation along the Cauvery path via Earth Engine
and save data/cauvery_profile.json.

Run once on a machine with GEE access:
    python fetch_cauvery_profile.py
    python fetch_cauvery_profile.py --spacing 1.0

Keep --spacing the same as river_plots.py (default 1.0 km) so the
profile lines up with the reaches.
"""
import argparse
import json
from pathlib import Path

from gee_client import init_ee
from river_plots import build_dense, DEFAULT_SPACING_KM

DATA_DIR = Path(__file__).parent / "data"
BATCH = 1000


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--spacing", type=float, default=DEFAULT_SPACING_KM)
    args = ap.parse_args()

    import ee
    print("Auth:", init_ee())

    dense = build_dense(args.spacing)
    print(f"Sampling {len(dense)} points ({dense[-1]['chainage_km']:.1f} km)")

    srtm = ee.Image("USGS/SRTMGL1_003").select("elevation")
    elevations = [None] * len(dense)

    for start in range(0, len(dense), BATCH):
        chunk = dense[start:start + BATCH]
        feats = [
            ee.Feature(ee.Geometry.Point([p["lon"], p["lat"]]), {"i": start + k})
            for k, p in enumerate(chunk)
        ]
        fc = ee.FeatureCollection(feats)
        sampled = srtm.sampleRegions(collection=fc, scale=30, geometries=False).getInfo()
        for f in sampled["features"]:
            props = f["properties"]
            elevations[int(props["i"])] = props.get("elevation")
        print(f"  sampled {min(start + BATCH, len(dense))}/{len(dense)}")

    missing = sum(1 for e in elevations if e is None)
    print(f"Done. {missing} points without a value.")

    out_points = [
        {"lat": p["lat"], "lon": p["lon"],
         "chainage_km": round(p["chainage_km"], 3), "elevation_m": e}
        for p, e in zip(dense, elevations)
    ]
    DATA_DIR.mkdir(exist_ok=True)
    out = DATA_DIR / "cauvery_profile.json"
    with open(out, "w", encoding="utf-8") as f:
        json.dump({"source": "USGS/SRTMGL1_003", "spacing_km": args.spacing,
                   "points": out_points}, f)
    print("Saved", out)


if __name__ == "__main__":
    main()
