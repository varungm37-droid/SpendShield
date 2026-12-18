from datetime import date, datetime
from database.db import get_connection


def _normalize_date(target_date):
    """Validate and format target_date as YYYY-MM-DD."""
    if isinstance(target_date, (date, datetime)):
        return target_date.strftime("%Y-%m-%d")

    date_str = str(target_date).strip()
    if not date_str:
        raise ValueError("Target date cannot be empty.")

    try:
        datetime.strptime(date_str, "%Y-%m-%d")
    except ValueError as exc:
        raise ValueError("Target date must be in YYYY-MM-DD format.") from exc

    return date_str


def create_goals_table():
    """Create the financial goals table if it does not exist."""
    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS financial_goals (
                goal_id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                goal_name TEXT NOT NULL,
                target_amount REAL NOT NULL CHECK(target_amount > 0),
                current_amount REAL DEFAULT 0 CHECK(current_amount >= 0),
                target_date TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(user_id)
            )
        """)

        connection.commit()

    finally:
        connection.close()


def create_goal(user_id, goal_name, target_amount, target_date, current_amount=0.0):
    """Create a new savings goal."""
    clean_name = goal_name.strip()
    if not clean_name:
        raise ValueError("Goal name cannot be empty.")

    if float(target_amount) <= 0:
        raise ValueError("Target amount must be greater than zero.")

    if float(current_amount) < 0:
        raise ValueError("Initial saved amount cannot be negative.")

    formatted_date = _normalize_date(target_date)
    create_goals_table()
    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            INSERT INTO financial_goals
            (user_id, goal_name, target_amount, current_amount, target_date)
            VALUES (?, ?, ?, ?, ?)
        """, (
            user_id,
            clean_name,
            float(target_amount),
            float(current_amount),
            formatted_date,
        ))

        connection.commit()
        return cursor.lastrowid

    finally:
        connection.close()


def get_goals(user_id):
    """Get all savings goals for a particular user."""
    create_goals_table()
    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT *
            FROM financial_goals
            WHERE user_id = ?
            ORDER BY goal_id DESC
        """, (user_id,))

        return [dict(row) for row in cursor.fetchall()]

    finally:
        connection.close()


def update_saved_amount(goal_id, user_id, current_amount):
    """Update only the saved amount of a user's goal."""
    if float(current_amount) < 0:
        raise ValueError("Saved amount cannot be negative.")

    create_goals_table()
    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            UPDATE financial_goals
            SET current_amount = ?
            WHERE goal_id = ? AND user_id = ?
        """, (float(current_amount), goal_id, user_id))

        connection.commit()
        return cursor.rowcount > 0

    finally:
        connection.close()


def update_goal(goal_id, user_id, goal_name, target_amount,
                current_amount, target_date):
    """Update an existing savings goal."""
    clean_name = goal_name.strip()
    if not clean_name:
        raise ValueError("Goal name cannot be empty.")

    if float(target_amount) <= 0:
        raise ValueError("Target amount must be greater than zero.")

    if float(current_amount) < 0:
        raise ValueError("Saved amount cannot be negative.")

    formatted_date = _normalize_date(target_date)
    create_goals_table()
    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            UPDATE financial_goals
            SET goal_name = ?,
                target_amount = ?,
                current_amount = ?,
                target_date = ?
            WHERE goal_id = ? AND user_id = ?
        """, (
            clean_name,
            float(target_amount),
            float(current_amount),
            formatted_date,
            goal_id,
            user_id
        ))

        connection.commit()
        return cursor.rowcount > 0

    finally:
        connection.close()


def delete_goal(goal_id, user_id):
    """Delete a savings goal belonging to the logged-in user."""
    create_goals_table()
    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            DELETE FROM financial_goals
            WHERE goal_id = ? AND user_id = ?
        """, (goal_id, user_id))

        connection.commit()
        return cursor.rowcount > 0

    finally:
        connection.close()


def get_goal_progress(user_id):
    """Calculate progress and remaining amount for each goal."""
    goals = get_goals(user_id)
    results = []

    for goal in goals:
        target = float(goal["target_amount"])
        saved = float(goal["current_amount"])

        progress = min((saved / target) * 100, 100) if target > 0 else 0.0
        remaining = max(target - saved, 0.0)

        results.append({
            **goal,
            "target_amount": target,
            "current_amount": saved,
            "progress": round(progress, 2),
            "remaining": round(remaining, 2),
            "completed": saved >= target
        })

    return results