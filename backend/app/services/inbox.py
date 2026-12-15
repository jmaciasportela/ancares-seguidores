"""Buzón anónimo de cada móvil: respuestas al feedback y solicitud de ser anotador.

Privacidad: el móvil manda su identificador aleatorio (el mismo que genera para el
aviso de uso) y aquí solo se guarda un hash propio del buzón, distinto del de las
estadísticas de uso, así que no se pueden cruzar. Solo quien tiene el id original
puede leer sus respuestas o recoger su activación. Todo se borra a los 180 días.
"""
import hashlib
from datetime import datetime, timedelta, timezone
from typing import Optional

from sqlalchemy import delete, func, or_, select
from sqlalchemy.orm import Session

from ..models import Feedback, Scorer, ScorerRequest

RETENTION = timedelta(days=180)
SHOW_DECIDED_FOR = timedelta(days=30)  # una solicitud rechazada se sigue viendo en el móvil un mes


def inbox_key(raw_id: str) -> str:
    return hashlib.sha256(("buzon:" + raw_id.strip().lower()).encode()).hexdigest()


def _aware(dt: Optional[datetime]) -> Optional[datetime]:
    return dt if dt is None or dt.tzinfo else dt.replace(tzinfo=timezone.utc)


def _iso(dt: Optional[datetime]) -> Optional[str]:
    return _aware(dt).isoformat() if dt else None


def latest_request(session: Session, key: str) -> Optional[ScorerRequest]:
    return session.scalars(
        select(ScorerRequest).where(ScorerRequest.device_key == key).order_by(ScorerRequest.id.desc())
    ).first()


def request_out(session: Session, req: Optional[ScorerRequest], now: datetime) -> Optional[dict]:
    """Lo que ve el móvil de su solicitud (nada si ya es antigua, si ya vio el aviso de activación
    o si después se revocó al anotador)."""
    if req is None:
        return None
    if req.status == "approved":
        scorer = session.get(Scorer, req.scorer_id) if req.scorer_id else None
        if req.notice_seen_at or not scorer or not scorer.active:
            return None
    if req.status == "rejected" and now - _aware(req.decided_at) > SHOW_DECIDED_FOR:
        return None
    return {
        "status": req.status,
        "name": req.name,
        "created_at": _iso(req.created_at),
        "message": req.admin_message if req.status == "rejected" else None,
        "seen": bool(req.notice_seen_at),
    }


def replies_out(session: Session, key: str) -> list:
    rows = session.scalars(
        select(Feedback).where(Feedback.device_key == key, Feedback.reply.is_not(None)).order_by(Feedback.replied_at.desc())
    ).all()
    return [
        {
            "id": f.id,
            "kind": f.kind,
            "message": f.message,
            "created_at": _iso(f.created_at),
            "reply": f.reply,
            "replied_at": _iso(f.replied_at),
            "seen": bool(f.reply_seen_at),
        }
        for f in rows
    ]


def collect_activation(session: Session, key: str, now: datetime) -> Optional[Scorer]:
    """Si al móvil le aprobaron la solicitud y aún no la ha recogido, devuelve su anotador (una sola vez)."""
    req = latest_request(session, key)
    if not req or req.status != "approved" or req.activated_at or not req.scorer_id:
        return None
    scorer = session.get(Scorer, req.scorer_id)
    if not scorer or not scorer.active:
        return None
    req.activated_at = now
    scorer.last_used_at = now
    session.commit()
    return scorer


def mark_seen(session: Session, key: str, reply_ids: list, notice: bool, now: datetime) -> None:
    if reply_ids:
        for f in session.scalars(
            select(Feedback).where(Feedback.device_key == key, Feedback.id.in_(reply_ids), Feedback.reply.is_not(None))
        ):
            f.reply_seen_at = f.reply_seen_at or now
    if notice:
        req = latest_request(session, key)
        if req and req.status in ("approved", "rejected") and not req.notice_seen_at:
            req.notice_seen_at = now
    session.commit()


def purge_old(session: Session, now: Optional[datetime] = None) -> int:
    """Privacidad: fuera los mensajes y solicitudes sin actividad en 180 días."""
    now = now or datetime.now(timezone.utc)
    limit = now - RETENTION
    gone = session.execute(
        delete(Feedback).where(func.coalesce(Feedback.replied_at, Feedback.created_at) < limit)
    ).rowcount or 0
    gone += session.execute(
        delete(ScorerRequest).where(
            or_(ScorerRequest.decided_at < limit, (ScorerRequest.decided_at.is_(None)) & (ScorerRequest.created_at < limit))
        )
    ).rowcount or 0
    session.commit()
    return gone
