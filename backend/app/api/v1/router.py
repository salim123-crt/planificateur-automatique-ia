from fastapi import APIRouter

from app.api.v1.planning import router as planning_router

api_router = APIRouter()
api_router.include_router(planning_router)


@api_router.get("/status", tags=["Status"])
async def api_status():
    return {
        "status": "ok",
        "features": [
            "restaurants",
            "employees",
            "schedule_generation",
        ],
    }
