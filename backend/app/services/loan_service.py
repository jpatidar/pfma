from typing import List, Optional
from app.models.loan import Loan, LoanCreate
from app.db.mongo import get_database
from bson import ObjectId

class LoanService:
    async def get_all_loans(self) -> List[Loan]:
        db = await get_database()
        collection = db.loans
        cursor = collection.find().sort("start_date", -1)
        loans = []
        async for doc in cursor:
            doc["_id"] = str(doc["_id"])
            loans.append(Loan(**doc))
        return loans

    async def get_loan_by_id(self, loan_id: str) -> Optional[Loan]:
        db = await get_database()
        collection = db.loans
        if not ObjectId.is_valid(loan_id):
            return None
        doc = await collection.find_one({"_id": ObjectId(loan_id)})
        if doc:
            doc["_id"] = str(doc["_id"])
            return Loan(**doc)
        return None

    async def create_loan(self, loan: LoanCreate) -> Loan:
        db = await get_database()
        collection = db.loans
        loan_dict = loan.model_dump()
        result = await collection.insert_one(loan_dict)
        created = await collection.find_one({"_id": result.inserted_id})
        created["_id"] = str(created["_id"])
        return Loan(**created)

    async def update_loan(self, loan_id: str, loan: LoanCreate) -> Optional[Loan]:
        db = await get_database()
        collection = db.loans
        if not ObjectId.is_valid(loan_id):
            return None
        loan_dict = loan.model_dump(exclude_unset=True)
        result = await collection.update_one(
            {"_id": ObjectId(loan_id)},
            {"$set": loan_dict}
        )
        if result.modified_count:
            updated = await collection.find_one({"_id": ObjectId(loan_id)})
            updated["_id"] = str(updated["_id"])
            return Loan(**updated)
        return None

    async def delete_loan(self, loan_id: str) -> bool:
        db = await get_database()
        collection = db.loans
        if not ObjectId.is_valid(loan_id):
            return False
        result = await collection.delete_one({"_id": ObjectId(loan_id)})
        return result.deleted_count > 0
