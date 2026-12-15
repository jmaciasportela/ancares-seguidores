"""Buzón anónimo: respuestas al feedback y solicitudes de anotador desde la app."""
from datetime import datetime, timedelta, timezone

from sqlalchemy import select

from app.db import SessionLocal
from app.models import Feedback, ScorerRequest
from app.services import inbox
from test_scoring import league, result  # noqa: F401  (fixture)

PHONE = "1b4e28ba-2fa1-11d2-883f-0016d3cca427"
OTHER = "6fa459ea-ee8a-3ca4-894e-db77e160355e"


def login(client):
    assert client.post("/api/admin/login", json={"password": "secreto"}).status_code == 200


def as_family(client):
    client.cookies.clear()


def test_reply_reaches_only_the_sender(client):
    assert client.post("/api/feedback", json={"message": "¿Habrá directo el sábado?", "device": PHONE}).status_code == 201
    assert client.post("/api/feedback", json={"message": "Mensaje sin buzón"}).status_code == 201

    # El servidor no guarda el id del móvil, solo un hash propio del buzón (distinto del de uso)
    with SessionLocal() as s:
        keys = {f.message: f.device_key for f in s.scalars(select(Feedback))}
    assert keys["¿Habrá directo el sábado?"] == inbox.inbox_key(PHONE) != PHONE
    assert keys["Mensaje sin buzón"] is None

    login(client)
    items = {i["message"]: i for i in client.get("/api/admin/feedback").json()}
    with_box, old = items["¿Habrá directo el sábado?"], items["Mensaje sin buzón"]
    assert with_box["can_reply"] and not old["can_reply"]
    r = client.put(f"/api/admin/feedback/{old['id']}/reply", json={"reply": "Hola"})
    assert r.status_code == 409
    r = client.put(f"/api/admin/feedback/{with_box['id']}/reply", json={"reply": "Sí, a las 10:30 🏐"})
    assert r.status_code == 200 and r.json()["reply"] == "Sí, a las 10:30 🏐" and not r.json()["reply_seen"]
    assert client.get("/api/admin/pending").json()["feedback"] == 1  # el antiguo sigue sin leer

    as_family(client)
    box = client.post("/api/inbox", json={"device": PHONE}).json()
    assert box["unseen"] == 1 and box["replies"][0]["reply"] == "Sí, a las 10:30 🏐"
    assert client.post("/api/inbox", json={"device": OTHER}).json() == {
        "activated": None, "replies": [], "request": None, "unseen": 0
    }
    # Otro móvil no puede marcar como vista una respuesta ajena
    client.post("/api/inbox/seen", json={"device": OTHER, "replies": [with_box["id"]]})
    assert client.post("/api/inbox", json={"device": PHONE}).json()["unseen"] == 1
    client.post("/api/inbox/seen", json={"device": PHONE, "replies": [with_box["id"]]})
    assert client.post("/api/inbox", json={"device": PHONE}).json()["unseen"] == 0

    login(client)
    assert next(i for i in client.get("/api/admin/feedback").json() if i["id"] == with_box["id"])["reply_seen"]


def test_inbox_rejects_bad_device(client):
    assert client.post("/api/inbox", json={"device": "corto"}).status_code == 422


def test_scorer_request_approved_activates_phone_once(client, league):  # noqa: F811
    cat, match = league
    as_family(client)
    r = client.post("/api/scorer/request", json={"device": PHONE, "name": "Marta", "category_id": cat["id"],
                                                 "note": "Madre de una jugadora"})
    assert r.status_code == 201 and r.json()["request"]["status"] == "pending"
    # Pedirlo otra vez actualiza la misma solicitud pendiente
    client.post("/api/scorer/request", json={"device": PHONE, "name": "Marta G.", "category_id": cat["id"]})
    box = client.post("/api/inbox", json={"device": PHONE}).json()
    assert box["request"]["status"] == "pending" and box["request"]["name"] == "Marta G." and box["unseen"] == 0
    assert client.get("/api/scorer/me").json()["scorer"] is False

    login(client)
    reqs = client.get("/api/admin/scorer-requests").json()
    assert len(reqs) == 1 and reqs[0]["category"] == "Infantil" and reqs[0]["note"] is None
    assert client.get("/api/admin/pending").json()["scorer_requests"] == 1
    approved = client.post(f"/api/admin/scorer-requests/{reqs[0]['id']}/approve", json={"name": "Marta"}).json()
    assert approved["status"] == "approved" and approved["scorer_id"]
    assert client.post(f"/api/admin/scorer-requests/{reqs[0]['id']}/reject", json={}).status_code == 409
    assert [s["name"] for s in client.get("/api/admin/scorers").json()] == ["Marta"]

    # Otro móvil no recoge la activación
    as_family(client)
    assert client.post("/api/inbox", json={"device": OTHER}).json()["activated"] is None
    assert client.get("/api/scorer/me").json()["scorer"] is False

    # El móvil que lo pidió queda activado al abrir la app, una sola vez
    box = client.post("/api/inbox", json={"device": PHONE}).json()
    assert box["activated"] == {"name": "Marta"}
    assert box["request"]["status"] == "approved" and box["unseen"] == 1
    assert client.get("/api/scorer/me").json() == {"scorer": True, "name": "Marta", "admin": False, "can_publish": True}
    r = client.post("/api/scoring/results", json=result(match))
    assert r.status_code == 200 and r.json()["provisional"]["by"] == "Marta"

    again = client.post("/api/inbox", json={"device": PHONE}).json()
    assert again["activated"] is None and again["unseen"] == 1  # el aviso sigue hasta que lo vea
    client.post("/api/inbox/seen", json={"device": PHONE, "notice": True})
    assert client.post("/api/inbox", json={"device": PHONE}).json() == {
        "activated": None, "replies": [], "request": None, "unseen": 0
    }

    # Revocarlo funciona como con cualquier anotador
    login(client)
    client.post(f"/api/admin/scorers/{approved['scorer_id']}/revoke")
    as_family(client)
    assert client.post("/api/scoring/results", json=result(match)).status_code == 401


def test_revoked_before_collecting_does_not_activate(client):
    client.post("/api/scorer/request", json={"device": PHONE, "name": "Luis"})
    login(client)
    req = client.get("/api/admin/scorer-requests").json()[0]
    approved = client.post(f"/api/admin/scorer-requests/{req['id']}/approve", json={}).json()
    client.post(f"/api/admin/scorers/{approved['scorer_id']}/revoke")
    as_family(client)
    box = client.post("/api/inbox", json={"device": PHONE}).json()
    assert box["activated"] is None and box["request"] is None
    assert client.get("/api/scorer/me").json()["scorer"] is False


def test_scorer_request_rejected_with_message(client):
    client.post("/api/scorer/request", json={"device": PHONE, "name": "Pepe"})
    login(client)
    req = client.get("/api/admin/scorer-requests").json()[0]
    client.post(f"/api/admin/scorer-requests/{req['id']}/reject", json={"message": "Ya hay anotador en tu equipo"})
    as_family(client)
    box = client.post("/api/inbox", json={"device": PHONE}).json()
    assert box["request"]["status"] == "rejected" and box["request"]["message"] == "Ya hay anotador en tu equipo"
    assert box["unseen"] == 1 and box["activated"] is None
    client.post("/api/inbox/seen", json={"device": PHONE, "notice": True})
    assert client.post("/api/inbox", json={"device": PHONE}).json()["unseen"] == 0
    # Puede volver a pedirlo: es una solicitud nueva
    client.post("/api/scorer/request", json={"device": PHONE, "name": "Pepe"})
    assert client.post("/api/inbox", json={"device": PHONE}).json()["request"]["status"] == "pending"


def test_scorer_request_honeypot(client):
    client.post("/api/scorer/request", json={"device": PHONE, "name": "Bot", "website": "http://spam"})
    login(client)
    assert client.get("/api/admin/scorer-requests").json() == []


def test_purge_old(client):
    now = datetime.now(timezone.utc)
    old, recent = now - timedelta(days=200), now - timedelta(days=10)
    key = inbox.inbox_key(PHONE)
    with SessionLocal() as s:
        s.add_all([
            Feedback(message="viejo", kind="otro", created_at=old, device_key=key),
            Feedback(message="viejo con respuesta reciente", kind="otro", created_at=old, device_key=key,
                     reply="ok", replied_at=recent),
            Feedback(message="reciente", kind="otro", created_at=recent),
            ScorerRequest(device_key=key, name="A", created_at=old),
            ScorerRequest(device_key=key, name="B", created_at=old, status="rejected", decided_at=old),
            ScorerRequest(device_key=key, name="C", created_at=old, status="rejected", decided_at=recent),
        ])
        s.commit()
        assert inbox.purge_old(s, now) == 3
        assert sorted(f.message for f in s.scalars(select(Feedback))) == ["reciente", "viejo con respuesta reciente"]
        assert [r.name for r in s.scalars(select(ScorerRequest))] == ["C"]
