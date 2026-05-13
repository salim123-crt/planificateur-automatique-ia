import datetime
import uuid
from enum import Enum

from pydantic import BaseModel, Field, field_validator


class ContractType(str, Enum):
    CDI_FULL = "cdi_full"
    CDI_PARTIAL = "cdi_partial"
    CDD = "cdd"
    STUDENT = "student"
    EXTRA = "extra"


class RestaurantCreate(BaseModel):
    name: str = Field(min_length=2, max_length=160)
    brand: str | None = Field(default=None, max_length=80)
    city: str | None = Field(default=None, max_length=120)


class RestaurantRead(RestaurantCreate):
    id: uuid.UUID


class EmployeeCreate(BaseModel):
    first_name: str = Field(min_length=1, max_length=100)
    last_name: str = Field(min_length=1, max_length=100)
    email: str | None = Field(default=None, max_length=255)
    phone: str | None = Field(default=None, max_length=20)
    contract_type: ContractType = ContractType.CDI_PARTIAL
    weekly_hours_contract: float = Field(default=24.0, ge=0, le=48)
    max_weekly_hours: float = Field(default=35.0, ge=0, le=48)
    min_weekly_hours: float = Field(default=0.0, ge=0, le=48)
    is_minor: bool = False

    @field_validator("email")
    @classmethod
    def validate_email(cls, value: str | None) -> str | None:
        if value is not None and "@" not in value:
            raise ValueError("email invalide")
        return value


class EmployeeRead(EmployeeCreate):
    id: uuid.UUID
    restaurant_id: uuid.UUID
    full_name: str


class CoverageRule(BaseModel):
    weekday: int = Field(ge=0, le=6)
    start_hour: int = Field(ge=0, le=23)
    end_hour: int = Field(ge=1, le=24)
    min_employees: int = Field(ge=1, le=50)
    position: str = Field(default="Service", max_length=100)


class GenerateScheduleRequest(BaseModel):
    week_start_date: datetime.date
    coverage: list[CoverageRule] = Field(default_factory=list)


class ShiftRead(BaseModel):
    employee_id: uuid.UUID
    employee_name: str
    date: datetime.date
    start_time: datetime.datetime
    end_time: datetime.datetime
    duration_hours: float
    break_minutes: int
    position: str


class ScheduleRead(BaseModel):
    id: uuid.UUID
    restaurant_id: uuid.UUID
    week_start_date: datetime.date
    week_end_date: datetime.date
    solver_status: str
    solver_duration_seconds: float
    shifts: list[ShiftRead]
    warnings: list[str] = Field(default_factory=list)
