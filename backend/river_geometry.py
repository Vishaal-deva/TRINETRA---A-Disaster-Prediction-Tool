"""Pure geometry helpers for the river path (no GEE, no rasterio)."""
import math

EARTH_RADIUS_KM = 6371.0088


def haversine_km(lat1, lon1, lat2, lon2):
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = p2 - p1
    dl = math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * EARTH_RADIUS_KM * math.asin(math.sqrt(a))


def densify(waypoints, spacing_km=1.0):
    """
    waypoints: list of (lat, lon). Returns list of dicts
    {lat, lon, chainage_km} with points at most spacing_km apart along
    each straight segment. Original waypoints are always kept.
    """
    if len(waypoints) < 2:
        raise ValueError("need at least 2 waypoints")
    if spacing_km <= 0:
        raise ValueError("spacing_km must be > 0")

    out = []
    chainage = 0.0
    for i in range(len(waypoints) - 1):
        lat1, lon1 = waypoints[i]
        lat2, lon2 = waypoints[i + 1]
        seg = haversine_km(lat1, lon1, lat2, lon2)
        steps = max(1, math.ceil(seg / spacing_km))
        for s in range(steps):
            t = s / steps
            out.append({
                "lat": lat1 + (lat2 - lat1) * t,
                "lon": lon1 + (lon2 - lon1) * t,
                "chainage_km": chainage + seg * t,
            })
        chainage += seg
    lat_end, lon_end = waypoints[-1]
    out.append({"lat": lat_end, "lon": lon_end, "chainage_km": chainage})
    return out


def snap_to_path(dense, lat, lon):
    """Index of the nearest dense point, and the distance to it in km."""
    best_i, best_d = 0, float("inf")
    for i, p in enumerate(dense):
        d = haversine_km(lat, lon, p["lat"], p["lon"])
        if d < best_d:
            best_i, best_d = i, d
    return best_i, best_d


def split_at_indices(dense, indices):
    """
    Split at the given point indices. Neighbouring reaches share their
    boundary point (exit of one = entry of the next). Returns a list of
    (start_idx, end_idx) pairs.
    """
    last = len(dense) - 1
    cuts = sorted(set([0] + [i for i in indices if 0 < i < last] + [last]))
    return [(cuts[k], cuts[k + 1]) for k in range(len(cuts) - 1)]


def split_equal_length(dense, n):
    """Split into n reaches of roughly equal river length."""
    if n < 1:
        raise ValueError("n must be >= 1")
    total = dense[-1]["chainage_km"]
    targets = [total * k / n for k in range(1, n)]
    indices = []
    for t in targets:
        j = min(range(len(dense)), key=lambda i: abs(dense[i]["chainage_km"] - t))
        indices.append(j)
    return split_at_indices(dense, indices)
