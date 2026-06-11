# Deprecated. Auth is handled by backend/auth/auth1.py.
from fastapi import APIRouter
router = APIRouter(prefix="/api/users", tags=["users"])

@router.get("/status")
async def users_status():
    return {"status": "Use /api/auth routes"}
