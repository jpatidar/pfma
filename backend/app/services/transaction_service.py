from typing import List, Optional
from app.models.transaction import Transaction, TransactionCreate
from app.db.mongo import get_database
from bson import ObjectId

class TransactionService:
    async def get_all_transactions(self) -> List[Transaction]:
        db = await get_database()
        collection = db.transactions
        cursor = collection.find()
        transactions = []
        async for doc in cursor:
            doc["_id"] = str(doc["_id"])
            transactions.append(Transaction(**doc))
        return transactions

    async def get_transaction_by_id(self, transaction_id: str) -> Optional[Transaction]:
        db = await get_database()
        collection = db.transactions
        if not ObjectId.is_valid(transaction_id):
            return None
        doc = await collection.find_one({"_id": ObjectId(transaction_id)})
        if doc:
            doc["_id"] = str(doc["_id"])
            return Transaction(**doc)
        return None

    async def create_transaction(self, transaction: TransactionCreate) -> Transaction:
        db = await get_database()
        collection = db.transactions
        transaction_dict = transaction.model_dump()
        result = await collection.insert_one(transaction_dict)
        created = await collection.find_one({"_id": result.inserted_id})
        created["_id"] = str(created["_id"])
        return Transaction(**created)

    async def update_transaction(self, transaction_id: str, transaction: TransactionCreate) -> Optional[Transaction]:
        db = await get_database()
        collection = db.transactions
        if not ObjectId.is_valid(transaction_id):
            return None
        transaction_dict = transaction.model_dump(exclude_unset=True)
        result = await collection.update_one(
            {"_id": ObjectId(transaction_id)},
            {"$set": transaction_dict}
        )
        if result.modified_count:
            updated = await collection.find_one({"_id": ObjectId(transaction_id)})
            updated["_id"] = str(updated["_id"])
            return Transaction(**updated)
        return None

    async def delete_transaction(self, transaction_id: str) -> bool:
        db = await get_database()
        collection = db.transactions
        if not ObjectId.is_valid(transaction_id):
            return False
        result = await collection.delete_one({"_id": ObjectId(transaction_id)})
        return result.deleted_count > 0
