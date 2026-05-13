import uuid
from dataclasses import dataclass, field

from app.schemas.planning import EmployeeCreate, EmployeeRead, RestaurantCreate, RestaurantRead, ScheduleRead


@dataclass
class InMemoryStore:
    restaurants: dict[uuid.UUID, RestaurantRead] = field(default_factory=dict)
    employees: dict[uuid.UUID, list[EmployeeRead]] = field(default_factory=dict)
    schedules: dict[uuid.UUID, list[ScheduleRead]] = field(default_factory=dict)

    def create_restaurant(self, payload: RestaurantCreate) -> RestaurantRead:
        restaurant = RestaurantRead(id=uuid.uuid4(), **payload.model_dump())
        self.restaurants[restaurant.id] = restaurant
        self.employees[restaurant.id] = []
        self.schedules[restaurant.id] = []
        return restaurant

    def list_restaurants(self) -> list[RestaurantRead]:
        return list(self.restaurants.values())

    def get_restaurant(self, restaurant_id: uuid.UUID) -> RestaurantRead | None:
        return self.restaurants.get(restaurant_id)

    def add_employee(self, restaurant_id: uuid.UUID, payload: EmployeeCreate) -> EmployeeRead:
        employee = EmployeeRead(
            id=uuid.uuid4(),
            restaurant_id=restaurant_id,
            full_name=f"{payload.first_name} {payload.last_name}",
            **payload.model_dump(),
        )
        self.employees.setdefault(restaurant_id, []).append(employee)
        return employee

    def list_employees(self, restaurant_id: uuid.UUID) -> list[EmployeeRead]:
        return self.employees.get(restaurant_id, [])

    def add_schedule(self, schedule: ScheduleRead) -> ScheduleRead:
        self.schedules.setdefault(schedule.restaurant_id, []).append(schedule)
        return schedule

    def list_schedules(self, restaurant_id: uuid.UUID) -> list[ScheduleRead]:
        return self.schedules.get(restaurant_id, [])


store = InMemoryStore()
