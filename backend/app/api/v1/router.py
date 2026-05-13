from fastapi import APIRouter

api_router = APIRouter()


@api_router.get("/status", tags=["Status"])
async def api_status():
    return {"status": "ok"}
