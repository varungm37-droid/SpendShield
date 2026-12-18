
import pandas as pd
from database.db import get_connection


def get_financial_summary(user_id):
    connection = get_connection()

    try:
        query = """
            SELECT amount, transaction_type
            FROM transactions
            WHERE user_id = ?
        """

        df = pd.read_sql_query(query, connection, params=(user_id,))

        if df.empty:
            return {
                "total_income": 0,
                "total_expenses": 0,
                "balance": 0,
                "savings_rate": 0
            }

        income = df.loc[
            df["transaction_type"] == "income", "amount"
        ].sum()

        expenses = df.loc[
            df["transaction_type"] == "expense", "amount"
        ].sum()

        balance = income - expenses
        savings_rate = (balance / income * 100) if income > 0 else 0

        return {
            "total_income": round(float(income), 2),
            "total_expenses": round(float(expenses), 2),
            "balance": round(float(balance), 2),
            "savings_rate": round(float(savings_rate), 2)
        }

    finally:
        connection.close()


def get_category_expenses(user_id):
    connection = get_connection()

    try:
        query = """
            SELECT category, SUM(amount) AS total
            FROM transactions
            WHERE user_id = ?
            AND transaction_type = 'expense'
            GROUP BY category
            ORDER BY total DESC
        """

        return pd.read_sql_query(query, connection, params=(user_id,))

    finally:
        connection.close()


def get_monthly_expenses(user_id):
    connection = get_connection()

    try:
        query = """
            SELECT
                strftime('%Y-%m', transaction_date) AS month,
                SUM(amount) AS total_expenses
            FROM transactions
            WHERE user_id = ?
            AND transaction_type = 'expense'
            GROUP BY month
            ORDER BY month
        """

        return pd.read_sql_query(query, connection, params=(user_id,))

    finally:
        connection.close()


def get_monthly_financial_analysis(user_id):
    connection = get_connection()

    try:
        query = """
            SELECT
                strftime('%Y-%m', transaction_date) AS month,

                SUM(
                    CASE WHEN transaction_type = 'income'
                    THEN amount ELSE 0 END
                ) AS income,

                SUM(
                    CASE WHEN transaction_type = 'expense'
                    THEN amount ELSE 0 END
                ) AS expenses

            FROM transactions
            WHERE user_id = ?
            GROUP BY month
            ORDER BY month
        """

        df = pd.read_sql_query(query, connection, params=(user_id,))

        if not df.empty:
            df["savings"] = df["income"] - df["expenses"]

            df["savings_rate"] = (
                df["savings"] /
                df["income"].replace(0, float("nan")) * 100
            ).fillna(0).round(2)

        return df

    finally:
        connection.close()


def get_highest_spending_category(user_id):
    df = get_category_expenses(user_id)

    if df.empty:
        return None

    return df.iloc[0]["category"]


def get_average_monthly_expenses(user_id):
    df = get_monthly_expenses(user_id)

    if df.empty:
        return 0

    return round(float(df["total_expenses"].mean()), 2)


def get_total_monthly_savings(user_id):
    df = get_monthly_financial_analysis(user_id)

    if df.empty:
        return 0

    return round(float(df["savings"].sum()), 2)


def get_financial_health_insights(user_id):
    summary = get_financial_summary(user_id)

    insights = []

    if summary["total_income"] == 0:
        insights.append(
            "Add income transactions to analyse your finances."
        )

    elif summary["balance"] < 0:
        insights.append(
            "Your expenses are higher than your income."
        )

    elif summary["savings_rate"] >= 20:
        insights.append(
            "Great! You are maintaining a healthy savings rate."
        )

    else:
        insights.append(
            "Try to increase your savings and control unnecessary expenses."
        )

    category = get_highest_spending_category(user_id)

    if category:
        insights.append(
            f"Your highest spending category is {category}."
        )

    average = get_average_monthly_expenses(user_id)

    if average > 0:
        insights.append(
            f"Your average monthly expenses are ₹{average:,.2f}."
        )

    return insights
