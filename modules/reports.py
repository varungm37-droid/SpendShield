
import pandas as pd
from io import BytesIO
from datetime import datetime

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
)


def prepare_transactions(transactions):
    """Convert transactions into a clean DataFrame."""

    if not transactions:
        return pd.DataFrame()

    df = pd.DataFrame(transactions)

    # Hide internal database identifiers
    hidden_columns = ["user_id"]
    df = df.drop(
        columns=hidden_columns,
        errors="ignore"
    )

    return df


def create_csv_report(transactions):
    """Generate CSV transaction report."""

    df = prepare_transactions(transactions)

    if df.empty:
        df = pd.DataFrame(
            columns=[
                "date",
                "type",
                "category",
                "amount",
                "description"
            ]
        )

    return df.to_csv(index=False).encode("utf-8-sig")


def create_pdf_report(
    transactions,
    summary,
    monthly_data,
    category_data
):
    """Generate professional financial PDF report."""

    buffer = BytesIO()

    document = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=18 * mm,
        leftMargin=18 * mm,
        topMargin=18 * mm,
        bottomMargin=18 * mm
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "ReportTitle",
        parent=styles["Title"],
        textColor=colors.HexColor("#123B65"),
        fontSize=23,
        spaceAfter=8
    )

    heading_style = ParagraphStyle(
        "SectionHeading",
        parent=styles["Heading2"],
        textColor=colors.HexColor("#123B65"),
        fontSize=14,
        spaceBefore=14,
        spaceAfter=8
    )

    normal_style = styles["Normal"]

    elements = []

    # TITLE
    elements.append(
        Paragraph("SpendShield", title_style)
    )

    elements.append(
        Paragraph(
            "Personal Financial Statement",
            styles["Heading2"]
        )
    )

    elements.append(
        Paragraph(
            f"Generated on: {datetime.now().strftime('%d %B %Y, %I:%M %p')}",
            normal_style
        )
    )

    elements.append(Spacer(1, 15))

    # FINANCIAL SUMMARY
    elements.append(
        Paragraph("Financial Summary", heading_style)
    )

    income = float(summary.get("total_income", 0) or 0)
    expenses = float(summary.get("total_expenses", 0) or 0)
    savings = float(summary.get("balance", income - expenses) or 0)
    savings_rate = float(summary.get("savings_rate", 0) or 0)

    summary_table = [
        ["Financial Metric", "Amount"],
        ["Total Income", f"Rs. {income:,.2f}"],
        ["Total Expenses", f"Rs. {expenses:,.2f}"],
        ["Total Savings", f"Rs. {savings:,.2f}"],
        ["Savings Rate", f"{savings_rate:.2f}%"]
    ]

    table = Table(
        summary_table,
        colWidths=[85 * mm, 75 * mm]
    )

    table.setStyle(
        TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0),
             colors.HexColor("#123B65")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ("PADDING", (0, 0), (-1, -1), 9),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("BACKGROUND", (0, 1), (-1, -1),
             colors.HexColor("#F2F6FA"))
        ])
    )

    elements.append(table)

    # MONTHLY REPORT
    elements.append(
        Paragraph("Monthly Financial Report", heading_style)
    )

    if monthly_data is not None and not monthly_data.empty:

        monthly_table = [
            ["Month", "Income", "Expenses", "Savings"]
        ]

        for _, row in monthly_data.iterrows():

            monthly_table.append([
                str(row.get("month", "")),
                f"Rs. {float(row.get('income', 0) or 0):,.2f}",
                f"Rs. {float(row.get('expenses', 0) or 0):,.2f}",
                f"Rs. {float(row.get('savings', 0) or 0):,.2f}"
            ])

        table = Table(
            monthly_table,
            repeatRows=1,
            colWidths=[35 * mm, 40 * mm, 40 * mm, 40 * mm]
        )

        table.setStyle(
            TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0),
                 colors.HexColor("#123B65")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                ("FONTSIZE", (0, 0), (-1, -1), 8),
                ("PADDING", (0, 0), (-1, -1), 7)
            ])
        )

        elements.append(table)

    else:
        elements.append(
            Paragraph("No monthly records available.", normal_style)
        )

    # CATEGORY REPORT
    elements.append(
        Paragraph("Category Spending Report", heading_style)
    )

    if category_data is not None and not category_data.empty:

        category_table = [
            ["Category", "Total Spending"]
        ]

        for _, row in category_data.iterrows():

            category_table.append([
                str(row.get("category", "")),
                f"Rs. {float(row.get('total', 0) or 0):,.2f}"
            ])

        table = Table(
            category_table,
            colWidths=[85 * mm, 75 * mm],
            repeatRows=1
        )

        table.setStyle(
            TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0),
                 colors.HexColor("#123B65")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                ("PADDING", (0, 0), (-1, -1), 8)
            ])
        )

        elements.append(table)

    else:
        elements.append(
            Paragraph("No category records available.", normal_style)
        )

    # TRANSACTION HISTORY
    elements.append(
        Paragraph("Transaction History", heading_style)
    )

    df = prepare_transactions(transactions)

    if not df.empty:

        preferred_columns = [
            col for col in [
                "date",
                "type",
                "category",
                "amount",
                "description"
            ]
            if col in df.columns
        ]

        if preferred_columns:

            df = df[preferred_columns].fillna("")

            transaction_table = [
                [str(col).title() for col in preferred_columns]
            ]

            for _, row in df.iterrows():

                transaction_table.append([
                    str(value)[:35]
                    for value in row.tolist()
                ])

            table = Table(
                transaction_table,
                repeatRows=1
            )

            table.setStyle(
                TableStyle([
                    ("BACKGROUND", (0, 0), (-1, 0),
                     colors.HexColor("#123B65")),
                    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                    ("GRID", (0, 0), (-1, -1), 0.4, colors.grey),
                    ("FONTSIZE", (0, 0), (-1, -1), 7),
                    ("PADDING", (0, 0), (-1, -1), 5)
                ])
            )

            elements.append(table)

        else:
            elements.append(
                Paragraph("No transaction details available.", normal_style)
            )

    else:
        elements.append(
            Paragraph("No transactions available.", normal_style)
        )

    # FOOTER
    elements.append(Spacer(1, 20))

    elements.append(
        Paragraph(
            "Generated by SpendShield | Personal Finance Management System",
            normal_style
        )
    )

    document.build(elements)

    buffer.seek(0)

    return buffer.getvalue()
