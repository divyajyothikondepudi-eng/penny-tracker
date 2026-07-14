from io import BytesIO
import os

from flask import send_file

from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    Image
)

from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import inch

from database.db import get_db_connection

from helpers.filter_helper import (
    build_reports_filter_conditions,
    build_budget_filter_conditions,
    get_reports_filter_label,
    get_export_filename
)

from helpers.finance_helper import calculate_summary

from helpers.chart_helper import (
    get_chart_data,
    create_trend_chart,
    create_pie_chart
)

from helpers.pdf_style_helper import (
    create_summary_table,
    create_income_table,
    create_expense_table,
    create_category_table,
    add_page_number
)


# PDF PAGE

def download_pdf(user_id):

    conn = get_db_connection()
    cursor = conn.cursor()

    (
        income_where,
        expense_where,
        budget_where,
        income_params,
        expense_params,
        budget_params,
        filter_day,
        filter_month,
        filter_year,
        filter_start,
        filter_end
    ) = build_reports_filter_conditions(user_id)

    summary = calculate_summary(
        cursor,
        income_where,
        expense_where,
        budget_where,
        income_params,
        expense_params,
        budget_params
    )

    chart_data = get_chart_data(
        cursor,
        income_where,
        expense_where,
        income_params,
        expense_params,
        filter_day,
        filter_month,
        filter_year
    )

    trend_chart_path = create_trend_chart(
        chart_data["trend_labels"],
        chart_data["income_values"],
        chart_data["expense_values"]
    )

    pie_chart_path = create_pie_chart(
        chart_data["pie_labels"],
        chart_data["pie_values"]
    )

    current_filter = get_reports_filter_label(
        filter_day,
        filter_month,
        filter_year,
        filter_start,
        filter_end
    )

    filename = get_export_filename(
        filter_day,
        filter_month,
        filter_year,
        filter_start,
        filter_end,
        "pdf"
    )

    # Income

    cursor.execute(f"""
        SELECT
            date,
            source,
            description,
            amount
        FROM income
        WHERE {income_where}
        ORDER BY date DESC
    """, income_params)


    styles = getSampleStyleSheet()

    income_records = cursor.fetchall()

    income_data = [["Date", "Source", "Description", "Amount"]]

    for record in income_records:
        income_data.append([
        record["date"],
        record["source"],
        Paragraph(
            record["description"] if record["description"] else "-",
            styles["BodyText"]
        ),
        f'₹{record["amount"]:,.2f}'
        ])

    # Expense

    cursor.execute(f"""
        SELECT
            date,
            category,
            description,
            amount
        FROM expense
        WHERE {expense_where}
        ORDER BY date DESC
    """, expense_params)

    expense_records = cursor.fetchall()

    expense_data = [["Date", "Category", "Description", "Amount"]]

    for record in expense_records:
        expense_data.append([
        record["date"],
        record["category"],
        Paragraph(
            record["description"] if record["description"] else "-",
            styles["BodyText"]
        ),
        f'₹{record["amount"]:,.2f}'
        ])

    # Category

    cursor.execute(f"""
        SELECT
            category,
            SUM(amount) AS total
        FROM expense
        WHERE {expense_where}
        GROUP BY category
        ORDER BY SUM(amount) DESC
    """, expense_params)

    category_summary = cursor.fetchall()

    category_data = [["Category", "Total"]]

    for record in category_summary:
        category_data.append([
        record["category"],
        f'₹{record["total"]:,.2f}'
        ])

    output = BytesIO()

    doc = SimpleDocTemplate(
        output,
        pagesize=A4,
        leftMargin=30,
        rightMargin=30,
        topMargin=30,
        bottomMargin=30
    )

    styles = getSampleStyleSheet()

    story = []

    title_style = styles["Heading1"]
    title_style.alignment = TA_CENTER

    story.append(
        Paragraph(
            "Penny Tracker Report",
            title_style
        )
    )

    story.append(Spacer(1, 0.20 * inch))

    filter_style = styles["Normal"]
    filter_style.alignment = TA_CENTER

    story.append(
        Paragraph(
            current_filter,
            filter_style
        )
    )

    story.append(Spacer(1, 0.30 * inch))

    story.append(
        Paragraph(
            "<b>Financial Summary</b>",
            styles["Heading2"]
        )
    )

    story.append(Spacer(1, 0.15 * inch))

    summary_data = [
        ["Metric", "Value"],
        ["Total Income", f'₹{summary["total_income"]:,.2f}'],
        ["Total Expense", f'₹{summary["total_expense"]:,.2f}'],
        ["Total Budget", f'₹{summary["total_budget"]:,.2f}'],
        ["Savings", f'₹{summary["savings"]:,.2f}'],
        ["Savings Rate", f'{summary["savings_rate"]}%'],
        ["Health Score", f'{summary["health_score"]}/100'],
        ["Health Status", summary["health_status"]],
        ["Top Category", summary["top_category"]],
        ["Spending Style", summary["spending_style"]]
    ]

    story.append(create_summary_table(summary_data))

    story.append(Spacer(1, 0.35 * inch))

    story.append(
        Paragraph(
            "<b>Income Records</b>",
            styles["Heading2"]
        )
    )

    story.append(Spacer(1, 0.10 * inch))

    story.append(create_income_table(income_data))

    story.append(Spacer(1, 0.30 * inch))

    story.append(
        Paragraph(
            "<b>Expense Records</b>",
            styles["Heading2"]
        )
    )

    story.append(Spacer(1, 0.10 * inch))

    story.append(create_expense_table(expense_data))

    story.append(Spacer(1, 0.30 * inch))

    story.append(
        Paragraph(
            "<b>Income vs Expense Trend</b>",
            styles["Heading2"]
        )
    )

    story.append(Spacer(1, 0.10 * inch))

    trend_img = Image(trend_chart_path)
    trend_img.drawWidth = 6.3 * inch
    trend_img.drawHeight = 3.6 * inch

    story.append(trend_img)

    story.append(Spacer(1, 0.25 * inch))

    story.append(
        Paragraph(
            "<b>Category Breakdown</b>",
            styles["Heading2"]
        )
    )

    story.append(Spacer(1, 0.10 * inch))

    story.append(create_category_table(category_data))

    story.append(Spacer(1, 0.20 * inch))

    pie_img = Image(pie_chart_path)
    pie_img.drawWidth = 5.8 * inch
    pie_img.drawHeight = 4.2 * inch

    story.append(pie_img)

    doc.build(
        story,
        onFirstPage=add_page_number,
        onLaterPages=add_page_number
    )

    output.seek(0)

    conn.close()

    return send_file(
        output,
        as_attachment=True,
        download_name=filename,
        mimetype="application/pdf"
    )