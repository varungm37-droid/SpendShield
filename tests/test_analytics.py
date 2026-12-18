
from database.db import create_tables
from modules.auth import register_user, login_user
from modules.transactions import add_transaction
from modules.analytics import (
    get_financial_summary,
    get_category_expenses,
    get_monthly_expenses
)

create_tables()

# Create test account if it doesn't exist
register_user(
    "analyticsuser",
    "analytics@gmail.com",
    "Test@123"
)

success, user = login_user("analyticsuser", "Test@123")

if success:

    user_id = user["user_id"]

    # Add sample data
    add_transaction(
        user_id, 50000, "income",
        "Salary", "Monthly salary", "2026-12-01"
    )

    add_transaction(
        user_id, 5000, "expense",
        "Food", "Food expenses", "2026-12-02"
    )

    add_transaction(
        user_id, 3000, "expense",
        "Transport", "Travel expenses", "2026-12-03"
    )

    print("\n--- FINANCIAL SUMMARY ---")
    print(get_financial_summary(user_id))

    print("\n--- CATEGORY EXPENSES ---")
    print(get_category_expenses(user_id))

    print("\n--- MONTHLY EXPENSES ---")
    print(get_monthly_expenses(user_id))

    print("\nAnalytics testing completed!")

else:
    print("Login failed:", user)

