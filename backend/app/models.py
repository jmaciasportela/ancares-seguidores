from datetime import date, datetime, timezone
from typing import List, Optional

from sqlalchemy import JSON, Boolean, Date, DateTime, ForeignKey, Integer, String, Text, UniqueConstraint, case
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .db import Base


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class Category(Base):
    __tablename__ = "categories"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(120))
    slug: Mapped[str] = mapped_column(String(120), unique=True, index=True)
    # Nombre de la competición tal y como aparece en los ficheros de la FVCL
    # (p. ej. "CRE Infantil Femenino Liga Oro"); sirve para asociar subidas.
    fvcl_name: Mapped[Optional[str]] = mapped_column(String(200))
    ranking_url: Mapped[Optional[str]] = mapped_column(String(500))
    calendar_url: Mapped[Optional[str]] = mapped_column(String(500))
    sort_order: Mapped[int] = mapped_column(Integer, default=0)
    active: Mapped[bool] = mapped_column(Boolean, default=True)
    # Formato de puntuación para el marcador (ver scoring_format.py); None = por defecto
    score_format: Mapped[Optional[dict]] = mapped_column(JSON)
    # Puntuación: "auto" (normativa FVCL y tabla oficial), "3-2-1-0" o "2-1-0"
    points_system: Mapped[Optional[str]] = mapped_column(String(10), default="auto")
    # "league": liga de la FVCL (Excel); "tournament": torneo que da de alta el admin a mano
    kind: Mapped[str] = mapped_column(String(20), default="league")
    # Cabeceras ETag/Last-Modified de la FVCL por URL, para preguntar si ha cambiado
    http_validators: Mapped[Optional[dict]] = mapped_column(JSON)

    @property
    def is_tournament(self) -> bool:
        return self.kind == "tournament"

    last_sync_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))
    data_updated_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))
    sync_status: Mapped[str] = mapped_column(String(20), default="pending")
    last_error: Mapped[Optional[str]] = mapped_column(Text)
    ranking_hash: Mapped[Optional[str]] = mapped_column(String(64))
    calendar_hash: Mapped[Optional[str]] = mapped_column(String(64))

    standings: Mapped[List["Standing"]] = relationship(
        back_populates="category", cascade="all, delete-orphan", order_by="Standing.position"
    )
    matches: Mapped[List["Match"]] = relationship(
        back_populates="category", cascade="all, delete-orphan", order_by="Match.order"
    )


class Standing(Base):
    __tablename__ = "standings"

    id: Mapped[int] = mapped_column(primary_key=True)
    category_id: Mapped[int] = mapped_column(ForeignKey("categories.id", ondelete="CASCADE"), index=True)
    position: Mapped[int] = mapped_column(Integer)
    team: Mapped[str] = mapped_column(String(200))
    points: Mapped[int] = mapped_column(Integer, default=0)
    played: Mapped[int] = mapped_column(Integer, default=0)
    won: Mapped[int] = mapped_column(Integer, default=0)
    lost: Mapped[int] = mapped_column(Integer, default=0)
    sets_for: Mapped[int] = mapped_column(Integer, default=0)
    sets_against: Mapped[int] = mapped_column(Integer, default=0)
    points_for: Mapped[int] = mapped_column(Integer, default=0)
    points_against: Mapped[int] = mapped_column(Integer, default=0)
    promotion: Mapped[Optional[str]] = mapped_column(String(50))
    is_ours: Mapped[bool] = mapped_column(Boolean, default=False)
    extra: Mapped[dict] = mapped_column(JSON, default=dict)

    category: Mapped[Category] = relationship(back_populates="standings")


class Match(Base):
    __tablename__ = "matches"

    id: Mapped[int] = mapped_column(primary_key=True)
    category_id: Mapped[int] = mapped_column(ForeignKey("categories.id", ondelete="CASCADE"), index=True)
    order: Mapped[int] = mapped_column(Integer)
    round_no: Mapped[int] = mapped_column(Integer)
    round_name: Mapped[str] = mapped_column(String(80))
    home: Mapped[Optional[str]] = mapped_column(String(200))
    away: Mapped[Optional[str]] = mapped_column(String(200))
    is_bye: Mapped[bool] = mapped_column(Boolean, default=False)
    starts_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), index=True)
    venue: Mapped[Optional[str]] = mapped_column(String(200))
    home_sets: Mapped[Optional[int]] = mapped_column(Integer)
    away_sets: Mapped[Optional[int]] = mapped_column(Integer)
    partials: Mapped[list] = mapped_column(JSON, default=list)
    raw_teams: Mapped[str] = mapped_column(String(400))
    raw_result: Mapped[Optional[str]] = mapped_column(String(400))
    is_ours: Mapped[bool] = mapped_column(Boolean, default=False)
    # Horario del Excel de la FVCL; `starts_at`/`venue` son los que valen (el admin puede cambiarlos)
    excel_starts_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))
    excel_venue: Mapped[Optional[str]] = mapped_column(String(200))
    schedule_override: Mapped[bool] = mapped_column(Boolean, default=False)

    category: Mapped[Category] = relationship(back_populates="matches")

    def excel_schedule(self):
        """(fecha, pabellón) tal y como vienen en el Excel, aunque el admin los haya cambiado."""
        if self.schedule_override:
            return self.excel_starts_at, self.excel_venue
        return self.starts_at, self.venue


class Feedback(Base):
    __tablename__ = "feedback"

    id: Mapped[int] = mapped_column(primary_key=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    name: Mapped[Optional[str]] = mapped_column(String(100))
    contact: Mapped[Optional[str]] = mapped_column(String(200))
    kind: Mapped[str] = mapped_column(String(20), default="otro")
    message: Mapped[str] = mapped_column(Text)
    read: Mapped[bool] = mapped_column(Boolean, default=False)
    # Buzón anónimo: hash del id aleatorio del móvil que lo envió (para que solo él vea la respuesta)
    device_key: Mapped[Optional[str]] = mapped_column(String(64), index=True)
    reply: Mapped[Optional[str]] = mapped_column(Text)
    replied_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))
    reply_seen_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))


class SyncLog(Base):
    __tablename__ = "sync_logs"

    id: Mapped[int] = mapped_column(primary_key=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, index=True)
    category_id: Mapped[Optional[int]] = mapped_column(ForeignKey("categories.id", ondelete="SET NULL"))
    kind: Mapped[str] = mapped_column(String(20))  # ranking | calendar
    source: Mapped[str] = mapped_column(String(20))  # auto | manual | share
    status: Mapped[str] = mapped_column(String(20))  # ok | unchanged | blocked | error
    message: Mapped[Optional[str]] = mapped_column(Text)
    details: Mapped[Optional[list]] = mapped_column(JSON)  # lista de cambios cuando hay novedades


class Team(Base):
    """Equipo visto en alguna clasificación; guarda su logo (si lo hay)."""

    __tablename__ = "teams"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(200))
    key: Mapped[str] = mapped_column(String(200), unique=True, index=True)  # nombre normalizado
    logo_file: Mapped[Optional[str]] = mapped_column(String(120))
    logo_source: Mapped[Optional[str]] = mapped_column(String(20))  # manual | fvcl
    logo_updated_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))
    logo_checked_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))  # última búsqueda en FVCL


class Scorer(Base):
    """Persona autorizada a publicar resultados provisionales (código de anotador)."""

    __tablename__ = "scorers"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100))
    code_hash: Mapped[str] = mapped_column(String(64), unique=True, index=True)
    active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    last_used_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))


class ScorerRequest(Base):
    """Solicitud de ser anotador hecha desde la app. Al aprobarla, el móvil que la pidió
    queda activado la próxima vez que abre la app (se identifica por el hash de su id aleatorio)."""

    __tablename__ = "scorer_requests"

    id: Mapped[int] = mapped_column(primary_key=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    device_key: Mapped[str] = mapped_column(String(64), index=True)
    name: Mapped[str] = mapped_column(String(100))
    category_id: Mapped[Optional[int]] = mapped_column(ForeignKey("categories.id", ondelete="SET NULL"))
    note: Mapped[Optional[str]] = mapped_column(String(300))
    status: Mapped[str] = mapped_column(String(20), default="pending")  # pending | approved | rejected
    admin_message: Mapped[Optional[str]] = mapped_column(String(500))
    scorer_id: Mapped[Optional[int]] = mapped_column(ForeignKey("scorers.id", ondelete="SET NULL"))
    decided_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))
    activated_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))  # el móvil recogió la activación
    notice_seen_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))  # vio el aviso (o el rechazo)


class ProvisionalResult(Base):
    """Resultado anotado desde el marcador, válido hasta que la FVCL publique el oficial.

    Se identifica el partido por clave natural (categoría, jornada, equipos) porque
    los partidos se borran y se vuelven a crear en cada importación del calendario.
    """

    __tablename__ = "provisional_results"
    __table_args__ = (UniqueConstraint("category_id", "round_no", "home_key", "away_key"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    category_id: Mapped[int] = mapped_column(ForeignKey("categories.id", ondelete="CASCADE"), index=True)
    round_no: Mapped[int] = mapped_column(Integer)
    home: Mapped[str] = mapped_column(String(200))
    away: Mapped[str] = mapped_column(String(200))
    home_key: Mapped[str] = mapped_column(String(200))
    away_key: Mapped[str] = mapped_column(String(200))
    home_sets: Mapped[int] = mapped_column(Integer)
    away_sets: Mapped[int] = mapped_column(Integer)
    partials: Mapped[list] = mapped_column(JSON, default=list)  # [[local, visitante, terminado], ...]
    finished_early: Mapped[bool] = mapped_column(Boolean, default=False)
    scorer_id: Mapped[Optional[int]] = mapped_column(ForeignKey("scorers.id", ondelete="SET NULL"))
    published_by: Mapped[str] = mapped_column(String(100))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


class Device(Base):
    """Dispositivo anónimo que usa la app (solo el hash de un id aleatorio del móvil)."""

    __tablename__ = "devices"

    id: Mapped[int] = mapped_column(primary_key=True)
    key: Mapped[str] = mapped_column(String(64), unique=True, index=True)
    first_seen: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    last_seen: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, index=True)
    installed: Mapped[bool] = mapped_column(Boolean, default=False)
    platform: Mapped[str] = mapped_column(String(20), default="otro")
    version: Mapped[Optional[str]] = mapped_column(String(20))
    visits: Mapped[int] = mapped_column(Integer, default=1)

    days: Mapped[List["DeviceDay"]] = relationship(back_populates="device", cascade="all, delete-orphan")


class DeviceDay(Base):
    """Días en que se usó cada dispositivo (para activos diarios y frecuencia)."""

    __tablename__ = "device_days"
    __table_args__ = (UniqueConstraint("device_id", "day"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    device_id: Mapped[int] = mapped_column(ForeignKey("devices.id", ondelete="CASCADE"), index=True)
    day: Mapped[date] = mapped_column(Date, index=True)

    device: Mapped[Device] = relationship(back_populates="days")



class Cheer(Base):
    """Ánimos acumulados por partido y frase (anónimos; misma clave natural que los provisionales)."""

    __tablename__ = "cheers"
    __table_args__ = (UniqueConstraint("category_id", "round_no", "home_key", "away_key", "kind"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    category_id: Mapped[int] = mapped_column(ForeignKey("categories.id", ondelete="CASCADE"), index=True)
    round_no: Mapped[int] = mapped_column(Integer)
    home_key: Mapped[str] = mapped_column(String(200))
    away_key: Mapped[str] = mapped_column(String(200))
    kind: Mapped[str] = mapped_column(String(20))
    count: Mapped[int] = mapped_column(Integer, default=0)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)



class LiveScore(Base):
    """Marcador en directo de un partido: lo emite el anotador principal y lo ve cualquiera.

    Misma clave natural que los provisionales (los partidos se recrean al importar).
    `live_id` es corto y estable para la URL del visor (#/directo/{live_id}).
    """

    __tablename__ = "live_scores"
    __table_args__ = (UniqueConstraint("category_id", "round_no", "home_key", "away_key"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    live_id: Mapped[str] = mapped_column(String(40), unique=True, index=True)
    category_id: Mapped[int] = mapped_column(ForeignKey("categories.id", ondelete="CASCADE"), index=True)
    round_no: Mapped[int] = mapped_column(Integer)
    home_key: Mapped[str] = mapped_column(String(200))
    away_key: Mapped[str] = mapped_column(String(200))
    scorer_id: Mapped[Optional[int]] = mapped_column(ForeignKey("scorers.id", ondelete="SET NULL"))  # None = admin
    lead_name: Mapped[str] = mapped_column(String(100))
    state: Mapped[Optional[dict]] = mapped_column(JSON)  # {format, sets:[[h,a,done]], serve, status, finished_early}
    seq: Mapped[int] = mapped_column(Integer, default=0)
    started_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)  # último contacto del principal
    ended_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))
    # Quién lo ha llevado, por orden: [{name, scorer_id, admin, from, to, how: start|relevo|retoma, stopped_by}]
    leads: Mapped[Optional[list]] = mapped_column(JSON)
    peak_viewers: Mapped[int] = mapped_column(Integer, default=0)  # máximo de personas viéndolo a la vez


class ScheduleOverride(Base):
    """Fecha, hora o pabellón cambiados a mano por el admin: mandan sobre el Excel.

    Misma clave natural que los provisionales (los partidos se recrean al
    importar): se vuelve a aplicar tras cada importación.
    """

    __tablename__ = "schedule_overrides"
    __table_args__ = (UniqueConstraint("category_id", "round_no", "home_key", "away_key"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    category_id: Mapped[int] = mapped_column(ForeignKey("categories.id", ondelete="CASCADE"), index=True)
    round_no: Mapped[int] = mapped_column(Integer)
    home_key: Mapped[str] = mapped_column(String(200))
    away_key: Mapped[str] = mapped_column(String(200))
    home: Mapped[str] = mapped_column(String(200))
    away: Mapped[str] = mapped_column(String(200))
    starts_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))  # None: la del Excel
    venue: Mapped[Optional[str]] = mapped_column(String(200))  # None: el del Excel
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

class Setting(Base):
    """Ajustes generales que cambia el admin (p. ej. la decoración de Navidad)."""

    __tablename__ = "settings"

    key: Mapped[str] = mapped_column(String(50), primary_key=True)
    value: Mapped[Optional[dict]] = mapped_column(JSON)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)


def competition_order():
    """Ligas siempre antes que torneos; dentro de cada grupo, el orden del admin."""
    return (case((Category.kind == "tournament", 1), else_=0), Category.sort_order, Category.name)
