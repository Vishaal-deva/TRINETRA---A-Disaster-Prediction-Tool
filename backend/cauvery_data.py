"""
Cauvery river data - single source of truth for the backend.

The path is a WAYPOINT APPROXIMATION (straight segments between known
places), not a surveyed centreline. It is meant to be replaced by a
DEM-derived channel once the Cauvery DEM has been run through
channel_extraction.py / flow_routing.py.

Waypoints are (lat, lon). The three natural blockages are included as
waypoints so the path actually passes through them.
"""

RIVER_ID = "cauvery"
RIVER_NAME = "Cauvery"

# (name, lat, lon) in source -> sink order
CAUVERY_WAYPOINTS = [
    ("Source region (Kodagu)", 12.3833, 75.5000),
    ("Upper Cauvery", 12.4500, 75.9500),
    ("KRS Dam", 12.4247, 76.5722),
    ("Talakadu reach", 12.2167, 76.9000),
    ("Shivanasamudra Gorge", 12.3000, 77.1770),
    ("Mekedatu Gorge", 12.25818, 77.44866),
    ("Hogenakkal Falls", 12.1182, 77.77385),
    ("Mettur Dam", 11.8000, 77.8000),
    ("Erode reach", 11.3410, 77.7172),
    ("Tiruchirappalli reach", 10.7905, 78.7047),
    ("Kallanai (Grand Anicut)", 10.8300, 78.8180),
    ("Delta (Thanjavur reach)", 10.7870, 79.1378),
    ("Bay of Bengal (sink)", 11.1500, 79.8500),
]

DAMS = {
    "harangi": {
        "label": "Harangi Dam", "lat": 12.4917, "lon": 75.9056,
        "type": "Tributary (Harangi River)", "mainstem": False,
        "capacity_km3": 0.24, "height_m": 50,
        "info": "Kodagu, Karnataka. Masonry dam, 164ft height, built 1969-1982. Irrigation supply.",
    },
    "hemavathi": {
        "label": "Hemavathi Dam", "lat": 12.9300, "lon": 76.2300,
        "type": "Tributary (Hemavathi River)", "mainstem": False,
        "capacity_km3": 1.05, "height_m": 45,
        "info": "Gorur, Hassan district, Karnataka. Built 1979. Drinking water & irrigation supply.",
    },
    "krs": {
        "label": "Krishna Raja Sagara (KRS) Dam", "lat": 12.4247, "lon": 76.5722,
        "type": "Mainstem", "mainstem": True,
        "capacity_km3": 1.37, "height_m": 40,
        "info": "Mandya, Karnataka. Gravity dam, 39.8m height, built 1911-1932. Supplies Bengaluru & Mysuru drinking water.",
    },
    "kabini": {
        "label": "Kabini Dam", "lat": 11.9735, "lon": 76.3528,
        "type": "Tributary (Kabini River)", "mainstem": False,
        "capacity_km3": 0.55, "height_m": 51,
        "info": "Beechanahalli, Mysore district, Karnataka. Built 1974. Height 166ft.",
    },
    "bhavanisagar": {
        "label": "Bhavanisagar Dam", "lat": 11.4423, "lon": 77.0734,
        "type": "Tributary (Bhavani River)", "mainstem": False,
        "capacity_km3": 0.93, "height_m": 34,
        "info": "Erode district, Tamil Nadu. One of world's largest earthen dams, built 1955.",
    },
    "mettur": {
        "label": "Mettur Dam", "lat": 11.8000, "lon": 77.8000,
        "type": "Mainstem", "mainstem": True,
        "capacity_km3": 2.64, "height_m": 37,
        "info": "Salem, Tamil Nadu. Largest dam in South India, 120ft height, built 1934. Real flood alert issued June 2025 to 10 downstream districts.",
    },
    "kallanai": {
        "label": "Kallanai (Grand Anicut)", "lat": 10.8300, "lon": 78.8180,
        "type": "Mainstem", "mainstem": True,
        "capacity_km3": 0.01, "height_m": 4,
        "info": "Tiruchirappalli, Tamil Nadu. Built ~100 CE by Chola king Karikalan. Oldest water-diversion structure in the world still active.",
    },
}

NATURAL_BLOCKAGES = {
    "shivanasamudra-gorge": {
        "label": "Shivanasamudra Gorge", "lat": 12.3000, "lon": 77.1770,
        "note": "Twin falls (Gaganachukki 90m / Bharachukki 69m) - river splits around an island and drops through a rocky segmented gorge.",
    },
    "mekedatu-gorge": {
        "label": "Mekedatu Gorge", "lat": 12.25818, "lon": 77.44866,
        "note": "River narrows from about 150m wide at the Sangama confluence to about 10m through a granite gorge - the sharpest natural constriction on the river.",
    },
    "hogenakkal-falls": {
        "label": "Hogenakkal Falls", "lat": 12.1182, "lon": 77.77385,
        "note": "Series of closely-spaced falls (up to 20m drop) cutting through rocky terrain before the river widens into the plains.",
    },
}
