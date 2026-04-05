from collections import defaultdict
from datetime import date, timedelta
from decimal import Decimal

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.transaction import Transaction, TransactionType
from app.schemas.summary import (
    CategoryTotal,
    DashboardSummary,
    RecentActivityItem,
    TrendPoint,
    TransactionTypeEnum,
)


def _sum_for_type(db: Session, t: TransactionType, filters) -> Decimal:
    stmt = select(func.coalesce(func.sum(Transaction.amount), 0)).where(Transaction.type == t)
    for clause in filters:
        stmt = stmt.where(clause)
    return Decimal(str(db.scalar(stmt) or 0))


def build_dashboard_summary(
    db: Session,
    *,
    date_from: date | None = None,
    date_to: date | None = None,
    recent_limit: int = 10,
) -> DashboardSummary:
    filters = []
    if date_from is not None:
        filters.append(Transaction.occurred_on >= date_from)
    if date_to is not None:
        filters.append(Transaction.occurred_on <= date_to)

    total_income = _sum_for_type(db, TransactionType.INCOME, filters)
    total_expenses = _sum_for_type(db, TransactionType.EXPENSE, filters)

    cat_stmt = (
        select(Transaction.category, Transaction.type, func.sum(Transaction.amount))
        .group_by(Transaction.category, Transaction.type)
        .order_by(Transaction.category)
    )
    for clause in filters:
        cat_stmt = cat_stmt.where(clause)
    category_totals: list[CategoryTotal] = []
    for cat, typ, total in db.execute(cat_stmt).all():
        category_totals.append(
            CategoryTotal(
                category=cat,
                type=TransactionTypeEnum(typ.value),
                total=Decimal(str(total)),
            )
        )

    recent_stmt = select(Transaction).order_by(Transaction.created_at.desc()).limit(recent_limit)
    for clause in filters:
        recent_stmt = recent_stmt.where(clause)
    recent_rows = list(db.scalars(recent_stmt).all())
    recent_activity = [
        RecentActivityItem(
            id=r.id,
            amount=r.amount,
            type=TransactionTypeEnum(r.type.value),
            category=r.category,
            occurred_on=r.occurred_on,
            created_at=r.created_at,
        )
        for r in recent_rows
    ]

    trend_stmt = select(Transaction.occurred_on, Transaction.type, Transaction.amount)
    for clause in filters:
        trend_stmt = trend_stmt.where(clause)
    rows = db.execute(trend_stmt).all()

    weekly: dict[tuple[int, int], dict[str, Decimal]] = defaultdict(
        lambda: {"income": Decimal("0"), "expense": Decimal("0")}
    )
    monthly: dict[tuple[int, int], dict[str, Decimal]] = defaultdict(
        lambda: {"income": Decimal("0"), "expense": Decimal("0")}
    )

    for occurred_on, typ, amount in rows:
        if not isinstance(occurred_on, date):
            continue
        amt = Decimal(str(amount))
        iso = occurred_on.isocalendar()
        wk_key = (iso.year, iso.week)
        mo_key = (occurred_on.year, occurred_on.month)
        bucket = "income" if typ == TransactionType.INCOME else "expense"
        weekly[wk_key][bucket] += amt
        monthly[mo_key][bucket] += amt

    def week_start(y: int, w: int) -> date:
        # Monday of ISO week
        jan4 = date(y, 1, 4)
        start = jan4 - timedelta(days=jan4.weekday()) + timedelta(weeks=w - 1)
        return start

    def month_start(y: int, m: int) -> date:
        return date(y, m, 1)

    weekly_trend = [
        TrendPoint(
            period_start=week_start(y, w),
            income=v["income"],
            expense=v["expense"],
            net=v["income"] - v["expense"],
        )
        for (y, w), v in sorted(weekly.items())
    ]
    monthly_trend = [
        TrendPoint(
            period_start=month_start(y, m),
            income=v["income"],
            expense=v["expense"],
            net=v["income"] - v["expense"],
        )
        for (y, m), v in sorted(monthly.items())
    ]

    return DashboardSummary(
        total_income=total_income,
        total_expenses=total_expenses,
        net_balance=total_income - total_expenses,
        category_totals=category_totals,
        recent_activity=recent_activity,
        weekly_trend=weekly_trend,
        monthly_trend=monthly_trend,
    )
