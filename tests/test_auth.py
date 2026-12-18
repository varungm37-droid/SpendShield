
from database.db import create_tables
from modules.auth import register_user, login_user

# Create database tables
create_tables()

# Register user
success, message = register_user(
    "testuser",
    "testuser@gmail.com",
    "Test@123"
)

print("Registration:", message)

# Login user
success, result = login_user("testuser", "Test@123")

if success:
    print("Login successful!")
    print("Welcome:", result["username"])
else:
    print("Login failed:", result)
