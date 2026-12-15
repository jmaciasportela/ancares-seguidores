"""Feedback de las familias y buzón anónimo de cada móvil (respuestas y solicitud de ser anotador)."""
from datetime import datetime, timezone

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Request, Response
from sqlalchemy.orm import Session

from ..auth import RateLimiter, set_scorer_session
from ..db import get_session
from ..models import Category, Feedback, ScorerRequest
from ..schemas import DeviceIn, FeedbackIn, InboxSeenIn, ScorerRequestIn
from ..services import inbox
from ..services.mailer import send_admin_email

router = APIRouter(prefix="/api", tags=["feedback"])
limiter = RateLimiter(limit=5, window=3600)
request_limiter = RateLimiter(limit=5, window=3600)
inbox_limiter = RateLimiter(limit=120, window=3600)

KIND_LABEL = {"error": "Error", "mejora": "Mejora", "otro": "Comentario"}


def _key(raw: str) -> str:
    raw = (raw or "").strip()
    if len(raw) < 8:
        raise HTTPException(status_code=400, detail="Identificador de móvil no válido")
    return inbox.inbox_key(raw)


@router.post("/feedback", status_code=201)
def create_feedback(
    data: FeedbackIn, request: Request, background: BackgroundTasks, session: Session = Depends(get_session)
):
    if data.website:  # bot: se responde OK pero no se guarda
        return {"ok": True}
    limiter.check(request)
    fb = Feedback(
        name=(data.name or "").strip() or None,
        contact=(data.contact or "").strip() or None,
        kind=data.kind,
        message=data.message.strip(),
        device_key=inbox.inbox_key(data.device) if data.device and len(data.device.strip()) >= 8 else None,
    )
    session.add(fb)
    session.commit()
    body = (
        f"Tipo: {KIND_LABEL[fb.kind]}\n"
        f"Nombre: {fb.name or '-'}\n"
        f"Contacto: {fb.contact or '-'}\n\n"
        f"{fb.message}\n"
    )
    if fb.device_key:
        body += "\nPuedes responder desde la app: Administración → Feedback.\n"
    reply_to = fb.contact if fb.contact and "@" in fb.contact else None
    background.add_task(send_admin_email, f"Nuevo feedback ({KIND_LABEL[fb.kind]})", body, reply_to)
    return {"ok": True}


@router.post("/scorer/request", status_code=201)
def request_scorer(
    data: ScorerRequestIn, request: Request, background: BackgroundTasks, session: Session = Depends(get_session)
):
    """Pedir ser anotador. Una sola solicitud pendiente por móvil: si ya hay una, se actualiza."""
    if data.website:
        return {"ok": True}
    request_limiter.check(request)
    key = _key(data.device)
    category = session.get(Category, data.category_id) if data.category_id else None
    req = inbox.latest_request(session, key)
    if req is None or req.status != "pending":
        req = ScorerRequest(device_key=key)
        session.add(req)
    req.name = data.name.strip()
    req.category_id = category.id if category else None
    req.note = (data.note or "").strip() or None
    req.created_at = datetime.now(timezone.utc)
    session.commit()
    body = (
        f"Nombre: {req.name}\n"
        f"Categoría: {category.name if category else '-'}\n"
        f"Comentario: {req.note or '-'}\n\n"
        "Apruébala o recházala en Administración → Anotadores. Al aprobarla, su móvil queda activado "
        "la próxima vez que abra la app.\n"
    )
    background.add_task(send_admin_email, f"Solicitud de anotador: {req.name}", body, None)
    return {"ok": True, "request": inbox.request_out(session, req, datetime.now(timezone.utc))}


@router.post("/inbox")
def get_inbox(data: DeviceIn, request: Request, response: Response, session: Session = Depends(get_session)):
    """Respuestas y estado de la solicitud de este móvil. Si le aprobaron como anotador, lo activa aquí."""
    inbox_limiter.check(request)
    key = _key(data.device)
    now = datetime.now(timezone.utc)
    out: dict = {"activated": None}
    scorer = inbox.collect_activation(session, key, now)
    if scorer:
        set_scorer_session(response, scorer.id)
        out["activated"] = {"name": scorer.name}
    replies = inbox.replies_out(session, key)
    req = inbox.request_out(session, inbox.latest_request(session, key), now)
    unseen = sum(not r["seen"] for r in replies)
    if req and req["status"] in ("approved", "rejected") and not req["seen"]:
        unseen += 1
    return {**out, "replies": replies, "request": req, "unseen": unseen}


@router.post("/inbox/seen")
def inbox_seen(data: InboxSeenIn, request: Request, session: Session = Depends(get_session)):
    inbox_limiter.check(request)
    inbox.mark_seen(session, _key(data.device), data.replies, data.notice, datetime.now(timezone.utc))
    return {"ok": True}
