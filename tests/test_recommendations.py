
from database.db import create_tables
from modules.auth import register_user, login_user
from modules.transactions import add_transaction
from modules.recommendations import generate_recommendations

create_tables()

register_user(
    "recommenduser",
    "recommend@gmail.com",
    "Test@123"
)

success, user = login_user("recommenduser", "Test@123")

if success:

    user_id = user["user_id"]

    # Sample financial data
    add_transaction(
        user_id, 50000, "income",
        "Salary", "Monthly salary", "2026-12-01"
    )

    add_transaction(
        user_id, 30000, "expense",
        "Shopping", "Shopping expenses", "2026-12-05"
    )

    add_transaction(
        user_id, 10000, "expense",
        "Food", "Food expenses", "2026-12-06"
    )

    # Generate recommendations
    recommendations = generate_recommendations(user_id)

    print("\n--- SPENDSHIELD SMART RECOMMENDATIONS ---")

    for number, recommendation in enumerate(
        recommendations, start=1
    ):
        print(f"{number}. {recommendation}")

    print("\nRecommendation Testing Completed!")

else:
    print("Login failed:", user)

