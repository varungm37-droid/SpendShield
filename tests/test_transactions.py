
from database.db import create_tables
from modules.auth import register_user, login_user
from modules.transactions import (
    add_transaction,
    get_transactions,
    delete_transaction
)

# Create database tables
create_tables()

# Create test user
register_user(
    "spendtest",
    "spendtest@gmail.com",
    "Test@123"
)

# Login
success, user = login_user("spendtest", "Test@123")

if success:
    user_id = user["user_id"]

    print("\n--- ADD TRANSACTIONS ---")

    print(add_transaction(
        user_id, 50000, "income",
        "Salary", "Monthly salary", "2026-12-01"
    ))

    print(add_transaction(
        user_id, 5000, "expense",
        "Food", "Monthly food expenses", "2026-12-02"
    ))

    print("\n--- TRANSACTION HISTORY ---")

    transactions = get_transactions(user_id)

    for transaction in transactions:
        print(transaction)

    print("\n--- DELETE TRANSACTION ---")

    if transactions:
        print(delete_transaction(
            transactions[0]["transaction_id"],
            user_id
        ))

    print("\nTransaction testing completed!")

else:
    print("Login failed:", user)
