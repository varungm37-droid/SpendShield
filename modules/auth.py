
import bcrypt
from database.db import get_connection


def register_user(username, email, password):
    username = username.strip()
    email = email.strip().lower()

    if not username or not email or not password:
        return False, "All fields are required."

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute(
            """
            SELECT user_id FROM users
            WHERE LOWER(TRIM(username)) = LOWER(?)
            OR LOWER(TRIM(email)) = ?
            """,
            (username, email)
        )

        if cursor.fetchone():
            return False, "Username or email already exists."

        hashed_password = bcrypt.hashpw(
            password.encode("utf-8"),
            bcrypt.gensalt()
        )

        cursor.execute(
            """
            INSERT INTO users (username, email, password_hash)
            VALUES (?, ?, ?)
            """,
            (username, email, hashed_password.decode("utf-8"))
        )

        connection.commit()

        return True, "Registration successful! Please login."

    except Exception as error:
        return False, str(error)

    finally:
        connection.close()


def login_user(username, password):
    username = username.strip()

    if not username or not password:
        return False, "Enter username and password."

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute(
            """
            SELECT * FROM users
            WHERE LOWER(TRIM(username)) = LOWER(?)
            LIMIT 1
            """,
            (username,)
        )

        user = cursor.fetchone()

        if user is None:
            return False, "Invalid username or password."

        stored_hash = user["password_hash"].encode("utf-8")

        if bcrypt.checkpw(
            password.encode("utf-8"),
            stored_hash
        ):
            return True, dict(user)

        return False, "Invalid username or password."

    except Exception as error:
        return False, str(error)

    finally:
        connection.close()
