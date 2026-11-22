"""Fechas de las jornadas de una liga.

El número de jornada no siempre dice cuándo se juega un partido: la FVCL adelanta
o aplaza partidos sueltos y a veces cambia el orden de las vueltas (el Ancares –
AULE de la jornada 11 se jugó en octubre, con la jornada 2). Para ordenar en el
tiempo («último resultado», racha, evolución) se usa la fecha real del partido y,
si se necesita una jornada, la «jornada de calendario» en la que cae (`slot_round`).
"""
from datetime import datetime, timedelta, timezone
from typing import Dict, Iterable, Optional

SHIFT = timedelta(days=5)  # margen para decir que un partido no se juega con el resto de su jornada


def aware(dt: Optional[datetime]) -> Optional[datetime]:
    """SQLite devuelve las fechas sin zona: se guardan en UTC."""
    if dt is not None and dt.tzinfo is None:
        return dt.replace(tzinfo=timezone.utc)
    return dt


def round_dates(matches: Iterable) -> Dict[int, datetime]:
    """Fecha típica (mediana) de cada jornada, con los partidos de todos los equipos que ya tienen fecha."""
    by_round: Dict[int, list] = {}
    for m in matches:
        if not m.is_bye and m.away and m.starts_at:
            by_round.setdefault(m.round_no, []).append(aware(m.starts_at))
    return {r: sorted(ds)[len(ds) // 2] for r, ds in by_round.items()}


def slot_round(when: Optional[datetime], own: int, rounds: Dict[int, datetime]) -> int:
    """Jornada de calendario en la que cae una fecha: la suya si se juega con el resto
    de su jornada y, si va adelantada o aplazada, la jornada con la fecha típica más cercana."""
    when = aware(when)
    if when is None or not rounds:
        return own
    typical = rounds.get(own)
    if typical is not None and abs(when - typical) <= SHIFT:
        return own
    return min(rounds, key=lambda r: (abs(rounds[r] - when), r))
