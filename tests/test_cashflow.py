
from database.db import create_tables
from modules.auth import register_user, login_user
from modules.transactions import add_transaction
from modules.cashflow import predict_monthly_expenses

create_tables()

# Create test account
register_user(
    "cashflowuser",
    "cashflow@gmail.com",
    "Test@123"
)

success, user = login_user("cashflowuser", "Test@123")

if success:

    user_id = user["user_id"]

    # Sample expenses across 6 months
    monthly_expenses = {
        "2026-07-10": 12000,
        "2026-08-10": 14000,
        "2026-09-10": 13000,
        "2026-10-10": 16000,
        "2026-11-10": 18000,
        "2026-12-10": 20000
    }

    for date, amount in monthly_expenses.items():

        add_transaction(
            user_id,
            amount,
            "expense",
            "General",
            "Monthly sample expense",
            date
        )

    # Run prediction
    result = predict_monthly_expenses(user_id)

    print("\n--- SPENDSHIELD CASH FLOW REPORT ---")

    if result["status"] == "success":

        print("Model:", result["model"])
        print("Last Month Expenses:",
              result["last_month_expenses"])

        print("Predicted Month:",
              result["predicted_month"])

        print("Predicted Expenses:",
              result["predicted_expenses"])

        print("\nMonthly History:")
        print(result["monthly_history"].to_string(index=False))

        print("\nCash Flow Prediction Completed!")

    else:
        print(result["message"])

else:
    print("Login failed:", user)

