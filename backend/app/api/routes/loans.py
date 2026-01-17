from fastapi import APIRouter, HTTPException
from typing import List
from app.models.loan import Loan, LoanCreate
from app.services.loan_service import LoanService

router = APIRouter()
loan_service = LoanService()

@router.get("", response_model=List[Loan])
async def get_loans():
    return await loan_service.get_all_loans()

@router.get("/{loan_id}", response_model=Loan)
async def get_loan(loan_id: str):
    loan = await loan_service.get_loan_by_id(loan_id)
    if not loan:
        raise HTTPException(status_code=404, detail="Loan not found")
    return loan

@router.post("", response_model=Loan, status_code=201)
async def create_loan(loan: LoanCreate):
    return await loan_service.create_loan(loan)

@router.put("/{loan_id}", response_model=Loan)
async def update_loan(loan_id: str, loan: LoanCreate):
    updated = await loan_service.update_loan(loan_id, loan)
    if not updated:
        raise HTTPException(status_code=404, detail="Loan not found")
    return updated

@router.delete("/{loan_id}", status_code=204)
async def delete_loan(loan_id: str):
    deleted = await loan_service.delete_loan(loan_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Loan not found")
