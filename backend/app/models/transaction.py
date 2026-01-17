from pydantic import BaseModel, Field, field_serializer
from typing import Annotated
from datetime import datetime
from bson import ObjectId

class TransactionBase(BaseModel):
    amount: float = Field(..., description="Transaction amount")
    description: str = Field(..., description="Transaction description")
    category: str = Field(..., description="Transaction category")
    date: datetime = Field(default_factory=datetime.utcnow, description="Transaction date")
    type: str = Field(..., description="Transaction type: income or expense")

class TransactionCreate(TransactionBase):
    pass

class Transaction(TransactionBase):
    id: str = Field(..., alias="_id")
    
    @field_serializer('id')
    def serialize_id(self, value: str, _info):
        return value
    
    class Config:
        populate_by_name = True
