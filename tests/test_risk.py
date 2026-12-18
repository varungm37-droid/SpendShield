
from database.db import create_tables
from modules.auth import register_user, login_user
from modules.transactions import add_transaction
from modules.risk_engine import calculate_financial_health

create_tables()

# Create test account
register_user(
    "riskuser",
    "risk@gmail.com",
    "Test@123"
)

success, user = login_user("riskuser", "Test@123")

if success:

    user_id = user["user_id"]

    # Add sample financial data
    add_transaction(
        user_id, 50000, "income",
        "Salary", "Monthly salary", "2026-12-01"
    )

    add_transaction(
        user_id, 35000, "expense",
        "Shopping", "Shopping expenses", "2026-12-05"
    )

    add_transaction(
        user_id, 8000, "expense",
        "Food", "Food expenses", "2026-12-06"
    )

    # Calculate financial health
    result = calculate_financial_health(user_id)

    print("\n--- SPENDSHIELD FINANCIAL RISK REPORT ---")

    print("Health Score:", result["health_score"], "/ 100")
    print("Risk Level:", result["risk_level"])
    print("Income:", result["income"])
    print("Expenses:", result["expenses"])
    print("Savings Rate:", result["savings_rate"], "%")

    print("\nDetected Risks:")

    if result["risks"]:
        for risk in result["risks"]:
            print("-", risk)
    else:
        print("No major financial risks detected.")

    print("\nRisk testing completed!")

else:
    print("Login failed:", user)
