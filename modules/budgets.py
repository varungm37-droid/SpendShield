import pandas as pd
from database.db import get_connection


def set_budget(user_id, category, budget_amount, budget_month):
    connection = get_connection()
    try:
        connection.execute("""
            INSERT INTO budgets (
                user_id, category, budget_amount, budget_month
            )
            VALUES (?, ?, ?, ?)
            ON CONFLICT(user_id, category, budget_month)
            DO UPDATE SET budget_amount = excluded.budget_amount
        """, (user_id, category, budget_amount, budget_month))
        connection.commit()
        return True
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()


def get_budgets(user_id, budget_month):
    connection = get_connection()
    try:
        query = """
            SELECT
                b.budget_id,
                b.category,
                b.budget_amount,
                COALESCE(SUM(t.amount), 0) AS spent
            FROM budgets b
            LEFT JOIN transactions t
                ON b.user_id = t.user_id
                AND b.category = t.category
                AND t.transaction_type = 'expense'
                AND strftime('%Y-%m', t.transaction_date) = b.budget_month
            WHERE b.user_id = ?
                AND b.budget_month = ?
            GROUP BY b.budget_id, b.category, b.budget_amount
            ORDER BY b.category
        """
        df = pd.read_sql_query(
            query, connection, params=(user_id, budget_month)
        )

        if not df.empty:
            df["remaining"] = df["budget_amount"] - df["spent"]
            df["usage_percentage"] = (
                df["spent"] / df["budget_amount"] * 100
            ).round(2)

            df["status"] = df["usage_percentage"].apply(
                lambda x: "Exceeded" if x >= 100
                else "Warning" if x >= 80
                else "On Track"
            )

        return df
    finally:
        connection.close()


def delete_budget(user_id, budget_id):
    connection = get_connection()
    try:
        cursor = connection.execute("""
            DELETE FROM budgets
            WHERE budget_id = ? AND user_id = ?
        """, (budget_id, user_id))
        connection.commit()
        return cursor.rowcount > 0
    finally:
        connection.close()


def get_budget_summary(user_id, budget_month):
    df = get_budgets(user_id, budget_month)

    if df.empty:
        return {
            "total_budget": 0,
            "total_spent": 0,
            "remaining": 0,
            "usage_percentage": 0
        }

    total_budget = float(df["budget_amount"].sum())
    total_spent = float(df["spent"].sum())

    return {
        "total_budget": round(total_budget, 2),
        "total_spent": round(total_spent, 2),
        "remaining": round(total_budget - total_spent, 2),
        "usage_percentage": round(
            total_spent / total_budget * 100, 2
        ) if total_budget > 0 else 0
    }
