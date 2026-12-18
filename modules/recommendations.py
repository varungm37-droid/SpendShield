
from modules.analytics import (
    get_financial_summary,
    get_category_expenses
)

from modules.risk_engine import calculate_financial_health


def generate_recommendations(user_id):

    summary = get_financial_summary(user_id)
    categories = get_category_expenses(user_id)
    health = calculate_financial_health(user_id)

    income = summary["total_income"]
    expenses = summary["total_expenses"]
    savings_rate = summary["savings_rate"]

    recommendations = []

    # Income check
    if income == 0:
        recommendations.append(
            "Add your income details to receive accurate financial insights."
        )
        return recommendations

    # Spending analysis
    expense_ratio = (expenses / income) * 100

    if expense_ratio > 90:
        recommendations.append(
            "Critical: Your expenses are consuming more than 90% of your income. Reduce non-essential spending."
        )

    elif expense_ratio > 75:
        recommendations.append(
            "Your spending is high. Try reducing unnecessary expenses."
        )

    elif expense_ratio > 60:
        recommendations.append(
            "Monitor your spending carefully to improve your financial position."
        )

    # Savings recommendations
    if savings_rate < 10:
        recommendations.append(
            "Your savings rate is below 10%. Start building an emergency fund."
        )

    elif savings_rate < 20:
        recommendations.append(
            "Try increasing your savings rate to at least 20%."
        )

    else:
        recommendations.append(
            "Good savings performance! Continue maintaining your savings habit."
        )

    # Category recommendations
    if not categories.empty:

        for _, row in categories.iterrows():

            category_ratio = (row["total"] / income) * 100

            if category_ratio > 30:
                recommendations.append(
                    f"Your {row['category']} spending is high. Review this category and set a monthly budget."
                )

    # Financial health recommendation
    if health["risk_level"] == "High":
        recommendations.append(
            "Your financial health risk is high. Review your spending and create a budget."
        )

    elif health["risk_level"] == "Medium":
        recommendations.append(
            "Your financial health needs improvement. Monitor expenses regularly."
        )

    else:
        recommendations.append(
            "Your financial health looks stable based on recorded transactions."
        )

    return recommendations
