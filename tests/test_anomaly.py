
from database.db import create_tables
from modules.auth import register_user, login_user
from modules.transactions import add_transaction
from modules.anomaly_detector import detect_spending_anomalies

create_tables()

# Create test account
register_user(
    "anomalyuser",
    "anomaly@gmail.com",
    "Test@123"
)

success, user = login_user("anomalyuser", "Test@123")

if success:

    user_id = user["user_id"]

    # Generate sample expense transactions
    expenses = [
        200, 250, 300, 220, 280,
        350, 400, 180, 320, 270,
        450, 500, 240, 300, 15000
    ]

    for index, amount in enumerate(expenses):

        add_transaction(
            user_id,
            amount,
            "expense",
            "Shopping",
            "Sample expense",
            f"2026-12-{index + 1:02d}"
        )

    # Run anomaly detection
    result = detect_spending_anomalies(user_id)

    print("\n--- SPENDSHIELD ANOMALY REPORT ---")

    if result["status"] == "success":

        print("Model:", "Isolation Forest")
        print("Total Transactions:",
              len(result["transactions"]))

        print("\nSuspicious Transactions:")
        print(result["anomalies"][
            ["transaction_id", "amount", "category", "status"]
        ].to_string(index=False))

        print("\nAnomaly Detection Completed!")

    else:
        print(result["message"])

else:
    print("Login failed:", user)

