
from modules.analytics import (
    get_financial_summary,
    get_category_expenses
)


def calculate_financial_health(user_id):

    summary = get_financial_summary(user_id)
    categories = get_category_expenses(user_id)

    income = summary["total_income"]
    expenses = summary["total_expenses"]
    savings_rate = summary["savings_rate"]

    score = 100
    risks = []

    # 1. Spending risk
    if income > 0:
        expense_ratio = (expenses / income) * 100

        if expense_ratio > 90:
            score -= 35
            risks.append("Critical spending: Expenses exceed 90% of income.")

        elif expense_ratio > 75:
            score -= 20
            risks.append("High spending: Expenses exceed 75% of income.")

        elif expense_ratio > 60:
            score -= 10
            risks.append("Moderate spending: Expenses exceed 60% of income.")

    else:
        score -= 30
        risks.append("No income recorded. Financial risk cannot be assessed reliably.")

    # 2. Savings risk
    if income > 0:
        if savings_rate < 10:
            score -= 25
            risks.append("Low savings rate: Below 10%.")

        elif savings_rate < 20:
            score -= 15
            risks.append("Savings rate needs improvement.")

    # 3. Category spending risk
    if not categories.empty and income > 0:

        for _, row in categories.iterrows():

            category_ratio = (row["total"] / income) * 100

            if category_ratio > 40:
                score -= 10
                risks.append(
                    f"High spending in {row['category']} category."
                )

    score = max(0, min(100, score))

    # 4. Risk classification
    if score >= 75:
        risk_level = "Low"

    elif score >= 50:
        risk_level = "Medium"

    else:
        risk_level = "High"

    return {
        "health_score": score,
        "risk_level": risk_level,
        "risks": risks,
        "income": income,
        "expenses": expenses,
        "savings_rate": savings_rate
    }
