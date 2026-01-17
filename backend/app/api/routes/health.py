from fastapi import APIRouter
from app.db.mongo import get_database

router = APIRouter()

@router.get("")
async def health_check():
    db = await get_database()
    try:
        await db.command("ping")
        return {"status": "healthy", "database": "connected"}
    except Exception as e:
        return {"status": "unhealthy", "database": "disconnected", "error": str(e)}
