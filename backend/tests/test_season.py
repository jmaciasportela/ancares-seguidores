from datetime import date, datetime

import pytest

from app.services import season


@pytest.mark.parametrize("day,expected", [
    (date(2026, 10, 31), None),
    (date(2026, 11, 1), "christmas"),
    (date(2026, 12, 25), "christmas"),
    (date(2026, 12, 26), "kings"),
    (date(2027, 1, 6), "kings"),
    (date(2027, 1, 7), None),  # se apaga sola
    (date(2027, 6, 1), None),
])
def test_by_date(day, expected):
    assert season.by_date(day) == expected


def test_modes():
    noche = datetime(2026, 12, 25, 23, 30, tzinfo=season.TZ)
    assert season.current("auto", noche) == "christmas"
    # Las 00:30 del 26 en Madrid son aún el 25 en UTC: manda la hora de Madrid
    assert season.current("auto", datetime(2026, 12, 25, 23, 30, tzinfo=season.TZ).replace(hour=0, day=26)) == "kings"
    assert season.current("off", noche) is None
    assert season.current("kings", datetime(2026, 7, 1, tzinfo=season.TZ)) == "kings"


def test_admin_toggles_and_home_shows_it(client):
    assert client.get("/api/home").json()["season"] is None
    assert client.put("/api/admin/season", json={"mode": "christmas"}).status_code == 401  # sin sesión
    client.post("/api/admin/login", json={"password": "secreto"})
    assert client.get("/api/admin/season").json() == {"mode": "off", "active": None}
    r = client.put("/api/admin/season", json={"mode": "kings"})
    assert r.json() == {"mode": "kings", "active": "kings"}
    assert client.get("/api/home").json()["season"] == "kings"
    assert client.put("/api/admin/season", json={"mode": "fiesta"}).status_code == 422
    client.put("/api/admin/season", json={"mode": "off"})
    assert client.get("/api/home").json()["season"] is None
