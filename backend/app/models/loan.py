from pydantic import BaseModel, Field, field_serializer
from datetime import datetime
from typing import Optional

class LoanBase(BaseModel):
    principal: float = Field(..., description="Loan principal amount", gt=0)
    interest: float = Field(default=0.0, description="Interest rate (percentage)", ge=0)
    start_date: datetime = Field(..., description="Loan start date")
    end_date: datetime = Field(..., description="Loan end date")
    emi_date: int = Field(default=1, description="EMI date (day of month)", ge=1, le=31)
    current_installment_number: int = Field(default=0, description="Current installment number", ge=0)
    current_emi_date: Optional[datetime] = Field(default=None, description="Current EMI date")
    
    # Allow additional fields from Excel
    class Config:
        extra = "allow"
        populate_by_name = True

class LoanCreate(LoanBase):
    pass

class Loan(LoanBase):
    id: str = Field(..., alias="_id")
    
    @field_serializer('id')
    def serialize_id(self, value: str, _info):
        return value
    
    class Config:
        extra = "allow"
        populate_by_name = True
