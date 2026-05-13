import datetime
import uuid
from enum import Enum as PyEnum

from sqlalchemy import Boolean, CheckConstraint, Date, DateTime, Enum, Float, ForeignKey, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, TimestampMixin, UUIDMixin


class ScheduleStatus(str, PyEnum):
    PENDING = "pending"
    COMPUTING = "computing"
    DONE = "done"
    FAILED = "failed"
    PUBLISHED = "published"
    ARCHIVED = "archived"


class Schedule(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "schedules"

    week_start_date: Mapped[datetime.date] = mapped_column(Date, nullable=False)
    week_end_date: Mapped[datetime.date] = mapped_column(Date, nullable=False)
    status: Mapped[ScheduleStatus] = mapped_column(
        Enum(ScheduleStatus),
        default=ScheduleStatus.PENDING,
        nullable=False,
        index=True,
    )
    celery_task_id: Mapped[str | None] = mapped_column(String(255), nullable=True)
    solver_status: Mapped[str | None] = mapped_column(String(50), nullable=True)
    solver_duration_seconds: Mapped[float | None] = mapped_column(Float, nullable=True)
    error_message: Mapped[str | None] = mapped_column(Text, nullable=True)

    restaurant_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("restaurants.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    restaurant: Mapped["Restaurant"] = relationship("Restaurant", back_populates="schedules")
    shifts: Mapped[list["Shift"]] = relationship(
        "Shift",
        back_populates="schedule",
        cascade="all, delete-orphan",
    )


class Shift(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "shifts"

    date: Mapped[datetime.date] = mapped_column(Date, nullable=False, index=True)
    start_time: Mapped[datetime.datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    end_time: Mapped[datetime.datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    duration_hours: Mapped[float] = mapped_column(Float, nullable=False)
    break_minutes: Mapped[int] = mapped_column(default=0, nullable=False)
    position: Mapped[str | None] = mapped_column(String(100), nullable=True)
    is_published: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    employee_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("employees.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    schedule_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("schedules.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    employee: Mapped["Employee"] = relationship("Employee", back_populates="shifts")
    schedule: Mapped["Schedule"] = relationship("Schedule", back_populates="shifts")

    __table_args__ = (
        CheckConstraint("end_time > start_time", name="check_shift_end_after_start"),
        CheckConstraint("duration_hours > 0 AND duration_hours <= 12", name="check_shift_duration_legal"),
    )
