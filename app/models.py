from datetime import datetime
from sqlalchemy import Boolean, DateTime, Enum, ForeignKey, Integer, JSON, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


def field_meta(verbose_name: str, *, comment: str | None = None) -> dict:
    """Формирует словарь метаданных поля для SQLAlchemy (аналог verbose_name из Django)."""
    meta: dict = {"verbose_name": verbose_name}
    if comment is not None:
        meta["comment"] = comment
    return meta


class DayTask(Base):
    """Модель задачи дня с временем старта, статусом, локацией и версией для кэша."""

    __tablename__ = "day_tasks"
    __table_args__ = {"comment": "Задачи дня"}

    id: Mapped[int] = mapped_column(
        primary_key=True,
        info=field_meta("ID задачи"),
    )
    title: Mapped[str] = mapped_column(
        String(200),
        comment="Название задачи",
        info=field_meta("Название", comment="Название задачи"),
    )
    start_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        index=True,
        comment="Время начала (UTC)",
        info=field_meta("Время начала", comment="Время начала (UTC)"),
    )
    duration_min: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True,
        comment="Длительность в минутах",
        info=field_meta("Длительность (мин)", comment="Длительность в минутах"),
    )

    status: Mapped[str] = mapped_column(
        Enum("active", "cancelled", "done", name="task_status"),
        default="active",
        index=True,
        comment="Статус задачи",
        info=field_meta("Статус", comment="Статус задачи"),
    )

    location_label: Mapped[str | None] = mapped_column(
        String(120),
        nullable=True,
        comment="Короткое название точки",
        info=field_meta("Точка (коротко)", comment="Короткое название точки"),
    )
    location_query: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True,
        comment="Адрес или запрос для поиска маршрута",
        info=field_meta("Адрес/запрос", comment="Адрес или запрос для поиска маршрута"),
    )

    version: Mapped[int] = mapped_column(
        Integer,
        default=1,
        comment="Версия для инвалидации кэша",
        info=field_meta("Версия", comment="Версия для инвалидации кэша"),
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        comment="Время обновления",
        info=field_meta("Обновлено", comment="Время обновления"),
    )

    route_snapshot: Mapped["RouteSnapshot | None"] = relationship(
        back_populates="task",
        uselist=False,
        cascade="all, delete-orphan",
    )


class RouteSnapshot(Base):
    """Снимок рассчитанного маршрута и автобусов до конкретной задачи."""

    __tablename__ = "route_snapshots"
    __table_args__ = {"comment": "Снимки маршрутов"}

    id: Mapped[int] = mapped_column(
        primary_key=True,
        info=field_meta("ID снимка"),
    )
    task_id: Mapped[int] = mapped_column(
        ForeignKey("day_tasks.id", ondelete="CASCADE"),
        unique=True,
        comment="Задача",
        info=field_meta("Задача", comment="Задача"),
    )

    origin_label: Mapped[str] = mapped_column(
        String(120),
        comment="Откуда едем",
        info=field_meta("Точка отправления", comment="Откуда едем"),
    )
    eta_minutes: Mapped[int] = mapped_column(
        Integer,
        comment="Время в пути (мин)",
        info=field_meta("Время в пути (мин)", comment="Время в пути (мин)"),
    )
    buses: Mapped[list[str]] = mapped_column(
        JSON,
        default=list,
        comment="Номера автобусов",
        info=field_meta("Автобусы", comment="Номера автобусов"),
    )
    leave_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        comment="Рекомендуемое время выхода",
        info=field_meta("Время выхода", comment="Рекомендуемое время выхода"),
    )

    source: Mapped[str] = mapped_column(
        String(20),
        default="fallback",
        comment="Источник расчёта",
        info=field_meta("Источник", comment="Источник расчёта"),
    )
    needs_recalc: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        comment="Требуется пересчёт",
        info=field_meta("Нужен пересчёт", comment="Требуется пересчёт"),
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        comment="Время обновления снимка",
        info=field_meta("Обновлено", comment="Время обновления снимка"),
    )

    task: Mapped["DayTask"] = relationship(back_populates="route_snapshot")