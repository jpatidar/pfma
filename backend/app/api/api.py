from fastapi import APIRouter
from app.api.routes import health, transactions, loans, import_loans, import_loans_file

api_router = APIRouter()

api_router.include_router(health.router, prefix="/health", tags=["health"])
api_router.include_router(transactions.router, prefix="/transactions", tags=["transactions"])
api_router.include_router(loans.router, prefix="/loans", tags=["loans"])
api_router.include_router(import_loans.router, prefix="/loans", tags=["loans"])
api_router.include_router(import_loans_file.router, prefix="/loans", tags=["loans"])