from fastapi.testclient import TestClient

from app.main import app


def test_generate_schedule_with_cp_sat_or_fallback():
    client = TestClient(app)

    restaurant_response = client.post(
        "/api/v1/restaurants",
        json={"name": "BK Gare", "brand": "Burger King", "city": "Lyon"},
    )
    assert restaurant_response.status_code == 201
    restaurant_id = restaurant_response.json()["id"]

    employees = [
        {"first_name": "Marie", "last_name": "Diallo", "weekly_hours_contract": 24, "max_weekly_hours": 28},
        {
            "first_name": "Lucas",
            "last_name": "Martin",
            "contract_type": "student",
            "weekly_hours_contract": 15,
            "max_weekly_hours": 18,
            "is_minor": True,
        },
        {"first_name": "Nora", "last_name": "Benali", "weekly_hours_contract": 30, "max_weekly_hours": 35},
        {"first_name": "Adam", "last_name": "Petit", "contract_type": "extra", "weekly_hours_contract": 12, "max_weekly_hours": 16},
    ]

    for employee in employees:
        response = client.post(f"/api/v1/restaurants/{restaurant_id}/employees", json=employee)
        assert response.status_code == 201

    schedule_response = client.post(
        f"/api/v1/restaurants/{restaurant_id}/schedules/generate",
        json={"week_start_date": "2026-05-18"},
    )

    assert schedule_response.status_code == 200
    body = schedule_response.json()
    assert body["solver_status"] in {"OPTIMAL", "FEASIBLE", "FALLBACK_FEASIBLE"}
    assert body["week_end_date"] == "2026-05-24"
    assert len(body["shifts"]) >= 14
