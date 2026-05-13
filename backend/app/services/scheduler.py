import datetime
import time
import uuid

from app.schemas.planning import CoverageRule, EmployeeRead, ScheduleRead, ShiftRead

try:
    from ortools.sat.python import cp_model
except ImportError:
    cp_model = None


DEFAULT_COVERAGE = [
    CoverageRule(weekday=day, start_hour=11, end_hour=14, min_employees=2, position="Rush midi")
    for day in range(7)
] + [
    CoverageRule(weekday=day, start_hour=18, end_hour=21, min_employees=2, position="Rush soir")
    for day in range(7)
]


def generate_week_schedule(
    restaurant_id: uuid.UUID,
    employees: list[EmployeeRead],
    week_start_date: datetime.date,
    coverage: list[CoverageRule] | None = None,
) -> ScheduleRead:
    started_at = time.perf_counter()
    rules = coverage or DEFAULT_COVERAGE
    warnings: list[str] = []

    if not employees:
        return ScheduleRead(
            id=uuid.uuid4(),
            restaurant_id=restaurant_id,
            week_start_date=week_start_date,
            week_end_date=week_start_date + datetime.timedelta(days=6),
            solver_status="FAILED_NO_EMPLOYEES",
            solver_duration_seconds=time.perf_counter() - started_at,
            shifts=[],
            warnings=["Aucun equipier actif disponible pour generer le planning."],
        )

    active_employees = [employee for employee in employees if employee.max_weekly_hours > 0]
    if cp_model is None:
        warnings.append("OR-Tools indisponible localement: fallback deterministe utilise.")
        shifts = _greedy_schedule(active_employees, week_start_date, rules)
        status = "FALLBACK_FEASIBLE"
    else:
        shifts, status = _ortools_schedule(active_employees, week_start_date, rules)
        if status == "INFEASIBLE":
            warnings.append("Solveur infaisable: fallback deterministe utilise pour garder une proposition.")
            shifts = _greedy_schedule(active_employees, week_start_date, rules)
            status = "FALLBACK_FEASIBLE"

    return ScheduleRead(
        id=uuid.uuid4(),
        restaurant_id=restaurant_id,
        week_start_date=week_start_date,
        week_end_date=week_start_date + datetime.timedelta(days=6),
        solver_status=status,
        solver_duration_seconds=round(time.perf_counter() - started_at, 4),
        shifts=shifts,
        warnings=warnings,
    )


def _ortools_schedule(
    employees: list[EmployeeRead],
    week_start_date: datetime.date,
    rules: list[CoverageRule],
) -> tuple[list[ShiftRead], str]:
    model = cp_model.CpModel()
    assignments: dict[tuple[int, int], cp_model.IntVar] = {}

    for employee_index, employee in enumerate(employees):
        for rule_index, _rule in enumerate(rules):
            assignments[(employee_index, rule_index)] = model.NewBoolVar(f"e{employee_index}_r{rule_index}")

    for rule_index, rule in enumerate(rules):
        model.Add(
            sum(assignments[(employee_index, rule_index)] for employee_index in range(len(employees)))
            >= rule.min_employees
        )

    for employee_index, employee in enumerate(employees):
        weekly_minutes = []
        for rule_index, rule in enumerate(rules):
            duration_minutes = (rule.end_hour - rule.start_hour) * 60
            weekly_minutes.append(assignments[(employee_index, rule_index)] * duration_minutes)
        model.Add(sum(weekly_minutes) <= int(employee.max_weekly_hours * 60))

        if employee.is_minor:
            for rule_index, rule in enumerate(rules):
                if rule.end_hour > 20 or rule.start_hour < 6:
                    model.Add(assignments[(employee_index, rule_index)] == 0)

    loads = []
    for employee_index, _employee in enumerate(employees):
        load = model.NewIntVar(0, 48 * 60, f"load_{employee_index}")
        model.Add(
            load
            == sum(
                assignments[(employee_index, rule_index)]
                * (rules[rule_index].end_hour - rules[rule_index].start_hour)
                * 60
                for rule_index in range(len(rules))
            )
        )
        loads.append(load)

    max_load = model.NewIntVar(0, 48 * 60, "max_load")
    min_load = model.NewIntVar(0, 48 * 60, "min_load")
    model.AddMaxEquality(max_load, loads)
    model.AddMinEquality(min_load, loads)
    model.Minimize(max_load - min_load)

    solver = cp_model.CpSolver()
    solver.parameters.max_time_in_seconds = 5
    result = solver.Solve(model)
    if result not in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        return [], "INFEASIBLE"

    shifts: list[ShiftRead] = []
    for employee_index, employee in enumerate(employees):
        for rule_index, rule in enumerate(rules):
            if solver.Value(assignments[(employee_index, rule_index)]) == 1:
                shifts.append(_build_shift(employee, week_start_date, rule))

    return shifts, "OPTIMAL" if result == cp_model.OPTIMAL else "FEASIBLE"


def _greedy_schedule(
    employees: list[EmployeeRead],
    week_start_date: datetime.date,
    rules: list[CoverageRule],
) -> list[ShiftRead]:
    shifts: list[ShiftRead] = []
    assigned_hours = {employee.id: 0.0 for employee in employees}

    for rule in rules:
        candidates = [
            employee
            for employee in employees
            if assigned_hours[employee.id] + (rule.end_hour - rule.start_hour) <= employee.max_weekly_hours
            and not (employee.is_minor and (rule.end_hour > 20 or rule.start_hour < 6))
        ]
        candidates.sort(key=lambda employee: (assigned_hours[employee.id], employee.full_name))
        for employee in candidates[: rule.min_employees]:
            shifts.append(_build_shift(employee, week_start_date, rule))
            assigned_hours[employee.id] += rule.end_hour - rule.start_hour

    return shifts


def _build_shift(employee: EmployeeRead, week_start_date: datetime.date, rule: CoverageRule) -> ShiftRead:
    shift_date = week_start_date + datetime.timedelta(days=rule.weekday)
    start_time = datetime.datetime.combine(shift_date, datetime.time(rule.start_hour, 0))
    end_time = datetime.datetime.combine(shift_date, datetime.time(rule.end_hour, 0))
    duration_hours = float(rule.end_hour - rule.start_hour)
    return ShiftRead(
        employee_id=employee.id,
        employee_name=employee.full_name,
        date=shift_date,
        start_time=start_time,
        end_time=end_time,
        duration_hours=duration_hours,
        break_minutes=20 if duration_hours >= 6 else 0,
        position=rule.position,
    )
