
import pandas as pd
import numpy as np
from sklearn.linear_model import LinearRegression
from database.db import get_connection


def predict_monthly_expenses(user_id):

    connection = get_connection()

    try:
        query = """
            SELECT transaction_date, amount
            FROM transactions
            WHERE user_id = ?
            AND transaction_type = 'expense'
        """

        df = pd.read_sql_query(
            query, connection, params=(user_id,)
        )

    finally:
        connection.close()

    if df.empty:
        return {
            "status": "insufficient_data",
            "message": "No expense transactions available."
        }

    df["transaction_date"] = pd.to_datetime(
        df["transaction_date"]
    )

    # Calculate monthly expenses
    df["month"] = (
        df["transaction_date"]
        .dt.to_period("M")
    )

    monthly = (
        df.groupby("month")["amount"]
        .sum()
        .reset_index()
    )

    monthly.columns = ["month", "expenses"]

    if len(monthly) < 3:
        return {
            "status": "insufficient_data",
            "message": "At least 3 months of expense history is required."
        }

    # Prepare machine learning data
    monthly["month_number"] = np.arange(len(monthly))

    X = monthly[["month_number"]]
    y = monthly["expenses"]

    # Train Linear Regression model
    model = LinearRegression()
    model.fit(X, y)

    # Predict next month
    next_month_number = len(monthly)

    prediction = model.predict(
        pd.DataFrame({
            "month_number": [next_month_number]
        })
    )[0]

    prediction = max(0, float(prediction))

    next_month = monthly["month"].iloc[-1] + 1

    return {
        "status": "success",
        "model": "Linear Regression",
        "last_month_expenses": round(
            float(monthly["expenses"].iloc[-1]), 2
        ),
        "predicted_expenses": round(prediction, 2),
        "predicted_month": str(next_month),
        "monthly_history": monthly
    }
