from datetime import date, datetime
from decimal import Decimal
from enum import Enum

from pydantic import BaseModel, ConfigDict, Field


class TransactionTypeEnum(str, Enum):
    income = "income"
    expense = "expense"


class TransactionBase(BaseModel):
    amount: Decimal = Field(..., gt=0, decimal_places=2, max_digits=14)
    type: TransactionTypeEnum
    category: str = Field(..., min_length=1, max_length=120)
    occurred_on: date
    notes: str | None = Field(None, max_length=4000)


class TransactionCreate(TransactionBase):
    pass


class TransactionUpdate(BaseModel):
    amount: Decimal | None = Field(None, gt=0, decimal_places=2, max_digits=14)
    type: TransactionTypeEnum | None = None
    category: str | None = Field(None, min_length=1, max_length=120)
    occurred_on: date | None = None
    notes: str | None = Field(None, max_length=4000)


class TransactionOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    amount: Decimal
    type: TransactionTypeEnum
    category: str
    occurred_on: date
    notes: str | None
    created_by_user_id: int | None
    created_at: datetime
