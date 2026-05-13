import datetime
import uuid
from enum import Enum as PyEnum

from sqlalchemy import Boolean, CheckConstraint, Date, Enum, Float, ForeignKey, String
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, TimestampMixin, UUIDMixin


class ContractType(str, PyEnum):
    CDI_FULL = "cdi_full"
    CDI_PARTIAL = "cdi_partial"
    CDD = "cdd"
    STUDENT = "student"
    EXTRA = "extra"


class Employee(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "employees"

    first_name: Mapped[str] = mapped_column(String(100), nullable=False)
    last_name: Mapped[str] = mapped_column(String(100), nullable=False)
    email: Mapped[str | None] = mapped_column(String(255), nullable=True, unique=True)
    phone: Mapped[str | None] = mapped_column(String(20), nullable=True)
    birth_date: Mapped[datetime.date | None] = mapped_column(Date, nullable=True)

    contract_type: Mapped[ContractType] = mapped_column(
        Enum(ContractType),
        default=ContractType.CDI_PARTIAL,
        nullable=False,
    )
    weekly_hours_contract: Mapped[float] = mapped_column(Float, default=24.0, nullable=False)
    max_weekly_hours: Mapped[float] = mapped_column(Float, default=48.0, nullable=False)
    min_weekly_hours: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    is_minor: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    restaurant_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("restaurants.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    restaurant: Mapped["Restaurant"] = relationship("Restaurant", back_populates="employees")
    availabilities: Mapped[list["Availability"]] = relationship(
        "Availability",
        back_populates="employee",
        cascade="all, delete-orphan",
    )
    shifts: Mapped[list["Shift"]] = relationship(
        "Shift",
        back_populates="employee",
        cascade="all, delete-orphan",
    )

    __table_args__ = (
        CheckConstraint("weekly_hours_contract >= 0", name="check_weekly_hours_positive"),
        CheckConstraint("max_weekly_hours <= 48", name="check_max_weekly_hours_legal"),
        CheckConstraint("min_weekly_hours >= 0", name="check_min_weekly_hours_positive"),
    )

    @property
    def full_name(self) -> str:
        return f"{self.first_name} {self.last_name}"
