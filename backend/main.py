"""
TRINETRA backend - Cauvery scope.

Serves the Cauvery path, dams, natural blockages and linked reaches.
Earth Engine is only touched by /api/gee-test and by
fetch_cauvery_profile.py, so the API starts without a GEE key.
"""
import json
import os
from pathlib import Path

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware

import cauvery_data as cd
import river_plots as rp

BASE_DIR = Path(__file__).parent
DATA_DIR = BASE_DIR / "data"
PROFILE_FILE = DATA_DIR / "cauvery_profile.json"

app = FastAPI(title="TRINETRA Backend (Cauvery)")

DEFAULT_ORIGINS = [
    "https://trinetra-frontend.onrender.com",
    "https://trinetra-lovat.vercel.app",
    "http://localhost:5173",
    "http://localhost:5174",
]
extra = [o.strip() for o in os.environ.get("ALLOWED_ORIGINS", "").split(",") if o.strip()]

app.add_middleware(
    CORSMiddleware,
    allow_origins=DEFAULT_ORIGINS + extra,
    allow_origin_regex=r"https://.*\.vercel\.app",
    allow_methods=["*"],
    allow_headers=["*"],
)


def load_profile():
    """Elevation profile from fetch_cauvery_profile.py, or None."""
    if not PROFILE_FILE.exists():
        return None
    with open(PROFILE_FILE, encoding="utf-8") as f:
        return json.load(f)


def elevations_for(dense, spacing_km):
    """Elevation list aligned with dense, or None if no matching profile."""
    prof = load_profile()
    if not prof or abs(prof.get("spacing_km", 0) - spacing_km) > 1e-9:
        return None
    pts = prof["points"]
    if len(pts) != len(dense):
        return None
    return [p["elevation_m"] for p in pts]


@app.get("/api/health")
def health_check():
    return {"status": "ok", "message": "TRINETRA backend is running", "river": cd.RIVER_NAME,
            "elevation_profile": PROFILE_FILE.exists()}


@app.get("/api/gee-test")
def gee_test():
    try:
        import ee
        from gee_client import init_ee
        method = init_ee()
        info = ee.Image("USGS/SRTMGL1_003").getInfo()
    except Exception as e:
        raise HTTPException(status_code=503, detail=f"Earth Engine not available: {e}")
    return {"connected": True, "auth": method, "dataset_id": info["id"]}


@app.get("/api/river")
def river_summary():
    dense = rp.build_dense()
    return {
        "id": cd.RIVER_ID,
        "name": cd.RIVER_NAME,
        "length_km": round(dense[-1]["chainage_km"], 1),
        "waypoints": len(cd.CAUVERY_WAYPOINTS),
        "path_note": "Waypoint approximation, not a DEM-derived centreline.",
        "elevation_profile": PROFILE_FILE.exists(),
    }


@app.get("/api/river-path")
def get_river_path(spacing_km: float = Query(rp.DEFAULT_SPACING_KM, gt=0.05, le=50)):
    dense = rp.build_dense(spacing_km)
    elev = elevations_for(dense, spacing_km)
    points = [
        {"lat": p["lat"], "lon": p["lon"], "chainage_km": round(p["chainage_km"], 3),
         "elevation": None if elev is None else elev[i]}
        for i, p in enumerate(dense)
    ]
    return {"river": cd.RIVER_ID, "count": len(points), "has_elevation": elev is not None,
            "points": points}


@app.get("/api/waypoints")
def get_waypoints():
    return {"river": cd.RIVER_ID,
            "waypoints": [{"name": n, "lat": la, "lon": lo} for n, la, lo in cd.CAUVERY_WAYPOINTS]}


@app.get("/api/dams")
def get_dams():
    return {"count": len(cd.DAMS), "dams": [{"id": k, **v} for k, v in cd.DAMS.items()]}


@app.get("/api/blockages")
def get_blockages():
    return {"count": len(cd.NATURAL_BLOCKAGES),
            "blockages": [{"id": k, **v} for k, v in cd.NATURAL_BLOCKAGES.items()]}


@app.get("/api/plots")
def get_plots(mode: str = Query("controls", pattern="^(controls|equal)$"),
              num: int = Query(8, ge=2, le=100),
              points: bool = False):
    dense = rp.build_dense()
    elev = elevations_for(dense, rp.DEFAULT_SPACING_KM)
    reaches, snaps = rp.build_reaches(dense, mode, num, elev)
    if not points:
        for r in reaches:
            r.pop("points", None)
    return {"river": cd.RIVER_ID, "mode": mode, "count": len(reaches),
            "has_elevation": elev is not None, "reaches": reaches}


@app.get("/api/profile")
def get_profile():
    prof = load_profile()
    if prof is None:
        raise HTTPException(
            status_code=404,
            detail="No elevation profile yet. Run: python fetch_cauvery_profile.py")
    return prof


@app.get("/api/legacy/rishiganga-path")
def legacy_rishiganga_path():
    """Old Rishiganga polyline, kept for reference only."""
    f = BASE_DIR / "full_river_polyline.npy"
    if not f.exists():
        raise HTTPException(status_code=404, detail="full_river_polyline.npy not found")
    import numpy as np
    poly = np.load(f)
    pts = [{"lat": float(p[0]), "lon": float(p[1]), "elevation": float(p[2])} for p in poly]
    return {"river": "rishiganga", "count": len(pts), "points": pts}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
