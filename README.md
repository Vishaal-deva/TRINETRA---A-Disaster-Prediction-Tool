# TRINETRA - Dam-Break Disaster Prediction TOOL
 SIH 2026, PS 26161 (NTRO, Software, Disaster Management)

## Current status (TRL 3)

Simulation link available (Demo)

Live demo: https://trinetra-lovat.vercel.app

| Component | Status |
|---|---|
| Cauvery river path (13 waypoints, ~607 km, source to Bay of Bengal) | Done (approximate, see Known limits) |
| Cauvery dams (7) and natural blockages (3: Shivanasamudra, Mekedatu, Hogenakkal) | Done |
| Cauvery split into 7 linked reaches (cut at mainstem dams and gorges) | Done |
| FastAPI backend serving the Cauvery path, dams, blockages and reaches | Done, tested |
| SRTM elevation profile along the Cauvery (1204 m at source to 4 m at sink) | Done (indicative, path is straight segments) |
| Cesium + Vite frontend with breach and inundation view | Working (carries its own copy of the Cauvery data) |
| Real DEM, depression fill + D8 flow routing, channel extraction (Rishiganga) | Done (reference pipeline) |
| CHIRPS rainfall pull (catchment rainfall depth to water volume) | In progress |
| Volume-based flood fill (bathtub model with a water budget) | Planned |
| Cauvery DEM through the D8 pipeline (DEM-derived centreline) | Planned |
| Hydrodynamic simulation core (SPH + Delft3D) | Planned |
| AI trigger classifier (breach probability) | Planned |
| Sentinel-1/2 data pulls | Planned |
| Authority dashboard | Planned |

## What it does

TRINETRA predicts dam-break and flash-flood events instead of only simulating them afterwards. It watches surrounding calamity signals (seismic, landslide, rainfall) together with abnormal water-pressure differential, and uses them as detection triggers for a downstream inundation forecast.

The demo is scoped to the Cauvery river: seven dams, three natural blockages, and a terrain-based breach and inundation view that starts at the dam you pick (Mettur by default). The terrain and flow-routing pipeline was first built and validated on a real Rishiganga tile and is kept in the repo as the reference implementation.

## Architecture

Open Data Layer -> GEE/API Integration -> Terrain & Flow Prep -> Simulation Core -> Risk & Trigger Fusion -> Inundation Forecast -> Historical Validation -> Decision Optimization -> Authority Dashboard

## Repository layout

```
backend/
  main.py                    FastAPI app (Cauvery API)
  cauvery_data.py            waypoints, dams, natural blockages (single source of truth)
  river_geometry.py          densify, snap, split helpers
  river_plots.py             split the river into linked reaches
  gee_client.py              lazy Earth Engine login (no key needed to start the API)
  fetch_cauvery_profile.py   sample SRTM elevation along the path
  tests/test_api.py          API tests
  dem_loader.py, flow_routing.py, channel_extraction.py, ...
                             Rishiganga DEM pipeline (reference)
frontend/                    Cesium + Vite app
```

## API

| Endpoint | Returns |
|---|---|
| GET /api/health | status |
| GET /api/river | name, length, whether an elevation profile exists |
| GET /api/river-path?spacing_km=1 | densified path points with chainage (and elevation once profiled) |
| GET /api/waypoints | the 13 named waypoints |
| GET /api/dams | 7 dams |
| GET /api/blockages | 3 natural blockages |
| GET /api/plots?mode=controls | linked reaches cut at dams and gorges |
| GET /api/plots?mode=equal&num=10 | equal-length reaches |
| GET /api/profile | SRTM elevation profile (404 until generated) |
| GET /api/gee-test | Earth Engine connectivity check |
| GET /api/legacy/rishiganga-path | old Rishiganga polyline, reference only |

## Tech stack

- Backend: Python, FastAPI, NumPy/SciPy, Google Earth Engine
- Frontend: CesiumJS, Vite
- Planned: DualSPHysics, Delft3D, PostGIS

## Run locally

### Backend

```
cd backend
pip install -r requirements.txt
uvicorn main:app --reload
```

The API starts without any Earth Engine key. Earth Engine is only used by `/api/gee-test` and `fetch_cauvery_profile.py`. For those, either put a service-account file named `gee_service_account.json` in `backend/` (never commit it), or run `earthengine authenticate` once. On Render the key is read from `/etc/secrets/gee_service_account.json`. Set `GEE_PROJECT` to override the Earth Engine project and `ALLOWED_ORIGINS` (comma separated) to add CORS origins.

Generate the elevation profile once:

```
python fetch_cauvery_profile.py
```

Run the tests:

```
pip install -r requirements-dev.txt
python -m pytest tests -q
```

### Frontend

```
cd frontend
npm install
npm run dev
```

Open the local URL that Vite prints. The frontend needs `VITE_CESIUM_ION_TOKEN` in `frontend/.env`.

## Roadmap

1. Run the Cauvery DEM through the D8 pipeline and replace the waypoint path with a DEM-derived centreline
2. Make the frontend read path, dams and reaches from the backend instead of its own copy
3. Simulation core for flood spread along the linked reaches
4. Trigger classifier on seismic, landslide, rainfall and pressure signals
5. Authority dashboard and deployment of backend and frontend

## Known limits

- The Cauvery path is a straight-segment approximation between known places, not a surveyed or DEM-derived centreline. The backend path also passes through the three gorges; the frontend's current copy does not, so the two paths differ slightly until the frontend reads from the API.
- The breach view is an elevation-based flood fill, not a hydrodynamic solve. It shows where water could go, not depth or timing.
- Dam capacity and height figures are entered by hand and have not been cross-checked against CWC records.
- On the Rishiganga tile, the dam site was never anchored to the real dam; the DEM max flow-accumulation point (30.40458 N, 79.73403 E) sits upstream of it.