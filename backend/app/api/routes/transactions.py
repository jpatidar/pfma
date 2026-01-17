from fastapi import APIRouter, HTTPException
from typing import List
from app.models.transaction import Transaction, TransactionCreate
from app.services.transaction_service import TransactionService

router = APIRouter()
transaction_service = TransactionService()

@router.get("", response_model=List[Transaction])
async def get_transactions():
    return await transaction_service.get_all_transactions()

@router.get("/{transaction_id}", response_model=Transaction)
async def get_transaction(transaction_id: str):
    transaction = await transaction_service.get_transaction_by_id(transaction_id)
    if not transaction:
        raise HTTPException(status_code=404, detail="Transaction not found")
    return transaction

@router.post("", response_model=Transaction, status_code=201)
async def create_transaction(transaction: TransactionCreate):
    return await transaction_service.create_transaction(transaction)

@router.put("/{transaction_id}", response_model=Transaction)
async def update_transaction(transaction_id: str, transaction: TransactionCreate):
    updated = await transaction_service.update_transaction(transaction_id, transaction)
    if not updated:
        raise HTTPException(status_code=404, detail="Transaction not found")
    return updated

@router.delete("/{transaction_id}", status_code=204)
async def delete_transaction(transaction_id: str):
    deleted = await transaction_service.delete_transaction(transaction_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Transaction not found")
