
import pandas as pd
from sklearn.ensemble import IsolationForest
from database.db import get_connection


def detect_spending_anomalies(user_id):

    connection = get_connection()

    try:
        query = """
            SELECT transaction_id, amount, category,
                   transaction_date
            FROM transactions
            WHERE user_id = ?
            AND transaction_type = 'expense'
        """

        df = pd.read_sql_query(
            query, connection, params=(user_id,)
        )

    finally:
        connection.close()

    if len(df) < 10:
        return {
            "status": "insufficient_data",
            "message": "At least 10 expense transactions are required.",
            "anomalies": pd.DataFrame(),
            "transactions": df
        }

    # Prepare machine learning features
    X = df[["amount"]].copy()

    # Train Isolation Forest model
    model = IsolationForest(
        n_estimators=100,
        contamination=0.10,
        random_state=42
    )

    model.fit(X)

    # Predict anomalies
    predictions = model.predict(X)

    df["prediction"] = predictions

    df["status"] = df["prediction"].map({
        1: "Normal",
        -1: "Suspicious"
    })

    # Get suspicious transactions
    anomalies = df[df["status"] == "Suspicious"].copy()

    return {
        "status": "success",
        "message": "Anomaly detection completed.",
        "anomalies": anomalies,
        "transactions": df
    }
