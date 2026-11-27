import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from fastapi.testclient import TestClient

import river_geometry as rg
from main import app

client = TestClient(app)


def test_health():
    r = client.get("/api/health")
    assert r.status_code == 200
    assert r.json()["river"] == "Cauvery"


def test_path_is_continuous_and_ordered():
    pts = client.get("/api/river-path").json()["points"]
    assert len(pts) > 500
    chain = [p["chainage_km"] for p in pts]
    assert chain == sorted(chain)
    for a, b in zip(pts, pts[1:]):
        assert rg.haversine_km(a["lat"], a["lon"], b["lat"], b["lon"]) <= 1.05


def test_dams_and_blockages():
    assert client.get("/api/dams").json()["count"] == 7
    assert client.get("/api/blockages").json()["count"] == 3


def test_reaches_are_linked():
    d = client.get("/api/plots?points=true").json()
    rs = d["reaches"]
    assert d["count"] == 7
    for a, b in zip(rs, rs[1:]):
        assert a["exit"] == {k: b["entry"][k] for k in a["exit"]}
        assert a["points"][-1] == b["points"][0]
    total = sum(r["length_km"] for r in rs)
    assert abs(total - client.get("/api/river").json()["length_km"]) < 0.5


def test_equal_split():
    d = client.get("/api/plots?mode=equal&num=10").json()
    assert d["count"] == 10
    lengths = [r["length_km"] for r in d["reaches"]]
    assert max(lengths) - min(lengths) < 2.5


def test_bad_params_rejected():
    assert client.get("/api/plots?mode=nonsense").status_code == 422
    assert client.get("/api/plots?num=1").status_code == 422
    assert client.get("/api/river-path?spacing_km=0").status_code == 422


def test_profile_404_without_file():
    # passes only while no profile has been generated
    from main import PROFILE_FILE
    if not PROFILE_FILE.exists():
        assert client.get("/api/profile").status_code == 404
