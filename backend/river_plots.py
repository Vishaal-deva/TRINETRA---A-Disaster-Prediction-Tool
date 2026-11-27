"""
Split the Cauvery into linked reaches ("plots").

Default mode splits at the hydrologically meaningful control points:
mainstem dams (KRS, Mettur, Kallanai) and natural blockages
(Shivanasamudra, Mekedatu, Hogenakkal). The exit point of each reach
is the entry point of the next.

Alternative: --equal N splits into N reaches of equal river length.

Usage:
    python river_plots.py                 # control-point split
    python river_plots.py --equal 12      # 12 equal-length reaches
    python river_plots.py --spacing 0.5   # denser path points

Writes data/cauvery_plots.json.
"""
import argparse
import json
from pathlib import Path

import cauvery_data as cd
import river_geometry as rg

DATA_DIR = Path(__file__).parent / "data"
DEFAULT_SPACING_KM = 1.0


def build_dense(spacing_km=DEFAULT_SPACING_KM):
    waypoints = [(lat, lon) for _, lat, lon in cd.CAUVERY_WAYPOINTS]
    return rg.densify(waypoints, spacing_km)


def control_points():
    """Mainstem dams + natural blockages as (key, label, kind, lat, lon)."""
    pts = []
    for key, d in cd.DAMS.items():
        if d["mainstem"]:
            pts.append((key, d["label"], "dam", d["lat"], d["lon"]))
    for key, b in cd.NATURAL_BLOCKAGES.items():
        pts.append((key, b["label"], "natural", b["lat"], b["lon"]))
    return pts


def build_reaches(dense, mode="controls", num=None, elevations=None):
    """
    Returns (reaches, snaps). elevations (optional) is a list aligned
    with dense; reach entry/exit elevation is filled in when given.
    """
    snaps = []
    if mode == "equal":
        pairs = rg.split_equal_length(dense, num or 8)
        entry_names = {}
        exit_names = {}
    else:
        indices = []
        entry_names, exit_names = {}, {}
        for key, label, kind, lat, lon in control_points():
            idx, dist = rg.snap_to_path(dense, lat, lon)
            snaps.append({"key": key, "label": label, "kind": kind,
                          "index": idx, "snap_distance_km": round(dist, 3)})
            indices.append(idx)
        pairs = rg.split_at_indices(dense, indices)
        for s in snaps:
            exit_names.setdefault(s["index"], s["label"])
            entry_names.setdefault(s["index"], s["label"])

    reaches = []
    for k, (a, b) in enumerate(pairs):
        start_label = "Source" if a == 0 else entry_names.get(a, f"km {dense[a]['chainage_km']:.0f}")
        end_label = "Sink" if b == len(dense) - 1 else exit_names.get(b, f"km {dense[b]['chainage_km']:.0f}")
        reach = {
            "id": k + 1,
            "name": f"{start_label} to {end_label}",
            "start_chainage_km": round(dense[a]["chainage_km"], 2),
            "end_chainage_km": round(dense[b]["chainage_km"], 2),
            "length_km": round(dense[b]["chainage_km"] - dense[a]["chainage_km"], 2),
            "n_points": b - a + 1,
            "entry": {"lat": dense[a]["lat"], "lon": dense[a]["lon"]},
            "exit": {"lat": dense[b]["lat"], "lon": dense[b]["lon"]},
            "points": [[p["lat"], p["lon"], round(p["chainage_km"], 3)] for p in dense[a:b + 1]],
        }
        if elevations is not None and len(elevations) == len(dense):
            reach["entry"]["elevation_m"] = elevations[a]
            reach["exit"]["elevation_m"] = elevations[b]
            reach["drop_m"] = None if (elevations[a] is None or elevations[b] is None) \
                else round(elevations[a] - elevations[b], 1)
        reaches.append(reach)
    return reaches, snaps


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--equal", type=int, default=None, help="N equal-length reaches")
    ap.add_argument("--spacing", type=float, default=DEFAULT_SPACING_KM)
    args = ap.parse_args()

    dense = build_dense(args.spacing)
    mode = "equal" if args.equal else "controls"
    reaches, snaps = build_reaches(dense, mode, args.equal)

    print(f"Cauvery path: {len(dense)} points, {dense[-1]['chainage_km']:.1f} km")
    for s in snaps:
        print(f"  snapped {s['label']}: {s['snap_distance_km']} km from path")
    print(f"Split into {len(reaches)} reaches ({mode}):")
    for r in reaches:
        print(f"  {r['id']:>2}. {r['name']}: {r['length_km']} km, {r['n_points']} pts")

    DATA_DIR.mkdir(exist_ok=True)
    out = DATA_DIR / "cauvery_plots.json"
    with open(out, "w", encoding="utf-8") as f:
        json.dump({"mode": mode, "spacing_km": args.spacing, "reaches": reaches}, f)
    print(f"Saved {out}")


if __name__ == "__main__":
    main()
