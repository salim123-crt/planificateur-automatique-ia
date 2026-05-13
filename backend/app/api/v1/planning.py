import uuid

from fastapi import APIRouter, HTTPException, status

from app.schemas.planning import (
    EmployeeCreate,
    EmployeeRead,
    GenerateScheduleRequest,
    RestaurantCreate,
    RestaurantRead,
    ScheduleRead,
)
from app.services.scheduler import generate_week_schedule
from app.services.store import store

router = APIRouter(prefix="/restaurants", tags=["Planning MVP"])


@router.post("", response_model=RestaurantRead, status_code=status.HTTP_201_CREATED)
async def create_restaurant(payload: RestaurantCreate) -> RestaurantRead:
    return store.create_restaurant(payload)


@router.get("", response_model=list[RestaurantRead])
async def list_restaurants() -> list[RestaurantRead]:
    return store.list_restaurants()


@router.get("/{restaurant_id}", response_model=RestaurantRead)
async def get_restaurant(restaurant_id: uuid.UUID) -> RestaurantRead:
    restaurant = store.get_restaurant(restaurant_id)
    if restaurant is None:
        raise HTTPException(status_code=404, detail="Restaurant introuvable")
    return restaurant


@router.post(
    "/{restaurant_id}/employees",
    response_model=EmployeeRead,
    status_code=status.HTTP_201_CREATED,
)
async def create_employee(restaurant_id: uuid.UUID, payload: EmployeeCreate) -> EmployeeRead:
    if store.get_restaurant(restaurant_id) is None:
        raise HTTPException(status_code=404, detail="Restaurant introuvable")
    if payload.min_weekly_hours > payload.max_weekly_hours:
        raise HTTPException(status_code=422, detail="min_weekly_hours doit etre <= max_weekly_hours")
    return store.add_employee(restaurant_id, payload)


@router.get("/{restaurant_id}/employees", response_model=list[EmployeeRead])
async def list_employees(restaurant_id: uuid.UUID) -> list[EmployeeRead]:
    if store.get_restaurant(restaurant_id) is None:
        raise HTTPException(status_code=404, detail="Restaurant introuvable")
    return store.list_employees(restaurant_id)


@router.post("/{restaurant_id}/schedules/generate", response_model=ScheduleRead)
async def generate_schedule(
    restaurant_id: uuid.UUID,
    payload: GenerateScheduleRequest,
) -> ScheduleRead:
    if store.get_restaurant(restaurant_id) is None:
        raise HTTPException(status_code=404, detail="Restaurant introuvable")
    schedule = generate_week_schedule(
        restaurant_id=restaurant_id,
        employees=store.list_employees(restaurant_id),
        week_start_date=payload.week_start_date,
        coverage=payload.coverage,
    )
    store.add_schedule(schedule)
    return schedule


@router.get("/{restaurant_id}/schedules", response_model=list[ScheduleRead])
async def list_schedules(restaurant_id: uuid.UUID) -> list[ScheduleRead]:
    if store.get_restaurant(restaurant_id) is None:
        raise HTTPException(status_code=404, detail="Restaurant introuvable")
    return store.list_schedules(restaurant_id)
