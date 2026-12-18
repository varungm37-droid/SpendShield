
from database.db import get_connection


def add_transaction(user_id, amount, transaction_type,
                   category, description, transaction_date):

    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute("""
            INSERT INTO transactions
            (user_id, amount, transaction_type, category,
             description, transaction_date)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            user_id,
            amount,
            transaction_type,
            category,
            description,
            transaction_date
        ))

        connection.commit()
        return True, "Transaction added successfully!"

    except Exception as error:
        return False, str(error)

    finally:
        connection.close()


def get_transactions(user_id):

    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute("""
            SELECT * FROM transactions
            WHERE user_id = ?
            ORDER BY transaction_date DESC, transaction_id DESC
        """, (user_id,))

        return [dict(row) for row in cursor.fetchall()]

    finally:
        connection.close()


def delete_transaction(transaction_id, user_id):

    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute("""
            DELETE FROM transactions
            WHERE transaction_id = ? AND user_id = ?
        """, (transaction_id, user_id))

        connection.commit()

        if cursor.rowcount > 0:
            return True, "Transaction deleted successfully!"

        return False, "Transaction not found."

    finally:
        connection.close()
