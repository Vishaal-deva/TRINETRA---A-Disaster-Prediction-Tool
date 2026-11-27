"""
Lazy Google Earth Engine initialisation.

Nothing here runs at import time, so the API can start (and serve the
Cauvery path, dams and reaches) even when no GEE key is present.
"""
import json
import os
from pathlib import Path

GEE_PROJECT = os.environ.get("GEE_PROJECT", "neon-flare-473204-u8")
RENDER_SECRET_PATH = "/etc/secrets/gee_service_account.json"
LOCAL_KEY_PATH = Path(__file__).parent / "gee_service_account.json"

_initialised = False


def init_ee():
    """Initialise Earth Engine once. Returns the auth method used."""
    global _initialised
    import ee  # imported lazily so a missing package does not break the API

    if _initialised:
        return "already-initialised"

    if os.path.exists(RENDER_SECRET_PATH):
        key_path = RENDER_SECRET_PATH
    elif LOCAL_KEY_PATH.exists():
        key_path = str(LOCAL_KEY_PATH)
    else:
        key_path = None

    if key_path:
        with open(key_path) as f:
            email = json.load(f)["client_email"]
        creds = ee.ServiceAccountCredentials(email, key_path)
        ee.Initialize(creds, project=GEE_PROJECT)
        method = "service-account"
    else:
        # Falls back to credentials from `earthengine authenticate`
        ee.Initialize(project=GEE_PROJECT)
        method = "user-credentials"

    _initialised = True
    return method
