from datetime import date
from enum import Enum
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.auth.dependencies import RequireAdmin, RequireAnalyst
from app.database import get_db
from app.models.transaction import TransactionType
from app.schemas.transaction import TransactionCreate, TransactionOut, TransactionUpdate
from app.services import transaction_service

router = APIRouter(prefix="/transactions", tags=["transactions"])


class TypeFilter(str, Enum):
    income = "income"
    expense = "expense"


@router.get("", response_model=list[TransactionOut])
def list_transactions(
    db: Annotated[Session, Depends(get_db)],
    auth_user: RequireAnalyst,
    date_from: date | None = None,
    date_to: date | None = None,
    category: str | None = None,
    type: TypeFilter | None = None,
    skip: Annotated[int, Query(ge=0)] = 0,
    limit: Annotated[int, Query(ge=1, le=500)] = 100,
) -> list[TransactionOut]:
    type_ = TransactionType(type.value) if type else None
    rows = transaction_service.list_transactions(
        db,
        date_from=date_from,
        date_to=date_to,
        category=category,
        type_=type_,
        skip=skip,
        limit=limit,
    )
    return [TransactionOut.model_validate(r) for r in rows]


@router.post("", response_model=TransactionOut, status_code=status.HTTP_201_CREATED)
def create_transaction(
    data: TransactionCreate,
    db: Annotated[Session, Depends(get_db)],
    auth_user: RequireAdmin,
) -> TransactionOut:
    row = transaction_service.create_transaction(db, data, auth_user)
    return TransactionOut.model_validate(row)


@router.get("/{transaction_id}", response_model=TransactionOut)
def get_transaction(
    transaction_id: int,
    db: Annotated[Session, Depends(get_db)],
    auth_user: RequireAnalyst,
) -> TransactionOut:
    row = transaction_service.get_transaction(db, transaction_id)
    if row is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Transaction not found")
    return TransactionOut.model_validate(row)


@router.patch("/{transaction_id}", response_model=TransactionOut)
def update_transaction(
    transaction_id: int,
    data: TransactionUpdate,
    db: Annotated[Session, Depends(get_db)],
    auth_user: RequireAdmin,
) -> TransactionOut:
    row = transaction_service.get_transaction(db, transaction_id)
    if row is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Transaction not found")
    row = transaction_service.update_transaction(db, row, data)
    return TransactionOut.model_validate(row)


@router.delete("/{transaction_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_transaction(
    transaction_id: int,
    db: Annotated[Session, Depends(get_db)],
    auth_user: RequireAdmin,
) -> None:
    row = transaction_service.get_transaction(db, transaction_id)
    if row is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Transaction not found")
    transaction_service.delete_transaction(db, row)
