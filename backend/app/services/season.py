"""Decoración de temporada: Navidad y Reyes.

El admin la activa o la desactiva. Activada (modo «auto») va por fechas, en hora
de Madrid:
  - de noviembre al 25 de diciembre: Navidad (Papá Noel, nieve, luces);
  - del 26 de diciembre al 6 de enero: Reyes (los Reyes Magos y la estrella);
  - el resto del año no se ve nada: se apaga sola el 7 de enero.
«christmas» y «kings» fuerzan una de las dos, sea la fecha que sea (para probarla).
"""
from datetime import date, datetime
from typing import Optional
from zoneinfo import ZoneInfo

from sqlalchemy.orm import Session

from ..models import Setting

KEY = "season"
MODES = ("off", "auto", "christmas", "kings")
TZ = ZoneInfo("Europe/Madrid")


def by_date(day: date) -> Optional[str]:
    if day.month == 11 or (day.month == 12 and day.day <= 25):
        return "christmas"
    if (day.month == 12 and day.day >= 26) or (day.month == 1 and day.day <= 6):
        return "kings"
    return None


def get_mode(session: Session) -> str:
    row = session.get(Setting, KEY)
    mode = (row.value or {}).get("mode") if row else None
    return mode if mode in MODES else "off"


def set_mode(session: Session, mode: str) -> None:
    row = session.get(Setting, KEY)
    if row is None:
        session.add(Setting(key=KEY, value={"mode": mode}))
    else:
        row.value = {"mode": mode}
    session.commit()


def current(mode: str, now: Optional[datetime] = None) -> Optional[str]:
    """Lo que se ve ahora: 'christmas', 'kings' o None."""
    if mode in ("christmas", "kings"):
        return mode
    if mode == "auto":
        return by_date((now or datetime.now(TZ)).astimezone(TZ).date())
    return None


def status(session: Session, now: Optional[datetime] = None) -> dict:
    mode = get_mode(session)
    return {"mode": mode, "active": current(mode, now)}
