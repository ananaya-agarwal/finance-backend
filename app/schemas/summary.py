from datetime import date, datetime
from decimal import Decimal
from enum import Enum

from pydantic import BaseModel, ConfigDict


class TransactionTypeEnum(str, Enum):
    income = "income"
    expense = "expense"


class CategoryTotal(BaseModel):
    category: str
    type: TransactionTypeEnum
    total: Decimal


class TrendPoint(BaseModel):
    period_start: date
    income: Decimal
    expense: Decimal
    net: Decimal


class RecentActivityItem(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    amount: Decimal
    type: TransactionTypeEnum
    category: str
    occurred_on: date
    created_at: datetime


class DashboardSummary(BaseModel):
    total_income: Decimal
    total_expenses: Decimal
    net_balance: Decimal
    category_totals: list[CategoryTotal]
    recent_activity: list[RecentActivityItem]
    weekly_trend: list[TrendPoint]
    monthly_trend: list[TrendPoint]
