"""Create demo users and sample transactions.

Run from the `finance_backend` directory:

    python -m scripts.seed
"""

from datetime import date, timedelta
from decimal import Decimal

from sqlalchemy import select

from app.database import SessionLocal, init_db
from app.models.transaction import Transaction, TransactionType
from app.models.user import User, UserRole
from app.security import hash_password


def main() -> None:
    init_db()
    db = SessionLocal()
    try:
        if db.scalars(select(User).where(User.email == "admin@example.com")).first():
            print("Seed already applied (admin@example.com exists).")
            return

        admin = User(
            email="admin@example.com",
            full_name="Admin User",
            hashed_password=hash_password("adminpass123"),
            role=UserRole.ADMIN,
            is_active=True,
        )
        analyst = User(
            email="analyst@example.com",
            full_name="Analyst User",
            hashed_password=hash_password("analystpass123"),
            role=UserRole.ANALYST,
            is_active=True,
        )
        viewer = User(
            email="viewer@example.com",
            full_name="Viewer User",
            hashed_password=hash_password("viewerpass123"),
            role=UserRole.VIEWER,
            is_active=True,
        )
        db.add_all([admin, analyst, viewer])
        db.commit()
        db.refresh(admin)

        today = date.today()
        samples = [
            Transaction(
                amount=Decimal("5000.00"),
                type=TransactionType.INCOME,
                category="Salary",
                occurred_on=today.replace(day=1),
                notes="Monthly salary",
                created_by_user_id=admin.id,
            ),
            Transaction(
                amount=Decimal("120.50"),
                type=TransactionType.EXPENSE,
                category="Utilities",
                occurred_on=today - timedelta(days=3),
                notes="Electricity",
                created_by_user_id=admin.id,
            ),
            Transaction(
                amount=Decimal("45.00"),
                type=TransactionType.EXPENSE,
                category="Food",
                occurred_on=today - timedelta(days=1),
                notes="Groceries",
                created_by_user_id=admin.id,
            ),
            Transaction(
                amount=Decimal("200.00"),
                type=TransactionType.INCOME,
                category="Freelance",
                occurred_on=today - timedelta(days=7),
                notes="Side project",
                created_by_user_id=admin.id,
            ),
        ]
        db.add_all(samples)
        db.commit()
        print("Seeded users: admin@example.com, analyst@example.com, viewer@example.com")
        print("Passwords: adminpass123, analystpass123, viewerpass123")
    finally:
        db.close()


if __name__ == "__main__":
    main()
