from datetime import date
from decimal import Decimal

from sqlalchemy import Select, select
from sqlalchemy.orm import Session

from app.models.transaction import Transaction, TransactionType
from app.models.user import User
from app.schemas.transaction import TransactionCreate, TransactionUpdate


def _apply_filters(
    stmt: Select,
    *,
    date_from: date | None,
    date_to: date | None,
    category: str | None,
    type_: TransactionType | None,
) -> Select:
    if date_from is not None:
        stmt = stmt.where(Transaction.occurred_on >= date_from)
    if date_to is not None:
        stmt = stmt.where(Transaction.occurred_on <= date_to)
    if category is not None:
        stmt = stmt.where(Transaction.category == category)
    if type_ is not None:
        stmt = stmt.where(Transaction.type == type_)
    return stmt


def list_transactions(
    db: Session,
    *,
    date_from: date | None = None,
    date_to: date | None = None,
    category: str | None = None,
    type_: TransactionType | None = None,
    skip: int = 0,
    limit: int = 100,
) -> list[Transaction]:
    stmt = select(Transaction).order_by(Transaction.occurred_on.desc(), Transaction.id.desc())
    stmt = _apply_filters(stmt, date_from=date_from, date_to=date_to, category=category, type_=type_)
    stmt = stmt.offset(skip).limit(min(limit, 500))
    return list(db.scalars(stmt).all())


def count_transactions(
    db: Session,
    *,
    date_from: date | None = None,
    date_to: date | None = None,
    category: str | None = None,
    type_: TransactionType | None = None,
) -> int:
    from sqlalchemy import func

    stmt = select(func.count()).select_from(Transaction)
    stmt = _apply_filters(stmt, date_from=date_from, date_to=date_to, category=category, type_=type_)
    return int(db.scalar(stmt) or 0)


def get_transaction(db: Session, transaction_id: int) -> Transaction | None:
    return db.get(Transaction, transaction_id)


def create_transaction(db: Session, data: TransactionCreate, actor: User) -> Transaction:
    row = Transaction(
        amount=Decimal(str(data.amount)),
        type=TransactionType(data.type.value),
        category=data.category.strip(),
        occurred_on=data.occurred_on,
        notes=data.notes,
        created_by_user_id=actor.id,
    )
    db.add(row)
    db.commit()
    db.refresh(row)
    return row


def update_transaction(db: Session, row: Transaction, data: TransactionUpdate) -> Transaction:
    if data.amount is not None:
        row.amount = Decimal(str(data.amount))
    if data.type is not None:
        row.type = TransactionType(data.type.value)
    if data.category is not None:
        row.category = data.category.strip()
    if data.occurred_on is not None:
        row.occurred_on = data.occurred_on
    if data.notes is not None:
        row.notes = data.notes
    db.commit()
    db.refresh(row)
    return row


def delete_transaction(db: Session, row: Transaction) -> None:
    db.delete(row)
    db.commit()
