from datetime import date
from typing import Annotated

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.auth.dependencies import RequireViewer
from app.database import get_db
from app.schemas.summary import DashboardSummary
from app.services.summary_service import build_dashboard_summary

router = APIRouter(prefix="/dashboard", tags=["dashboard"])


@router.get("/summary", response_model=DashboardSummary)
def dashboard_summary(
    db: Annotated[Session, Depends(get_db)],
    auth_user: RequireViewer,
    date_from: date | None = None,
    date_to: date | None = None,
    recent_limit: Annotated[int, Query(ge=1, le=50)] = 10,
) -> DashboardSummary:
    return build_dashboard_summary(db, date_from=date_from, date_to=date_to, recent_limit=recent_limit)
