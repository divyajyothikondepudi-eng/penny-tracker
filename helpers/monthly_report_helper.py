import sqlite3
from datetime import date, timedelta

from helpers.finance_helper import (
    calculate_summary,
    generate_smart_insight
)


def get_monthly_summary(user_id):

    # -----------------------------
    # Previous Month Date Range
    # -----------------------------

    today = date.today()

    first_day_this_month = today.replace(day=1)

    last_day_previous_month = first_day_this_month - timedelta(days=1)

    first_day_previous_month = last_day_previous_month.replace(day=1)

    start_date = first_day_previous_month.strftime("%Y-%m-%d")

    end_date = last_day_previous_month.strftime("%Y-%m-%d")

    # -----------------------------
    # Database
    # -----------------------------

    conn = sqlite3.connect("database/pennytracker.db")

    cursor = conn.cursor()

    income_where = """
    user_id=?
    AND date>=?
    AND date<=?
    """

    expense_where = """
    user_id=?
    AND date>=?
    AND date<=?
    """

    income_params = (

        user_id,

        start_date,

        end_date

    )

    expense_params = (

        user_id,

        start_date,

        end_date

    )

    summary = calculate_summary(

        cursor,

        user_id,

        income_where,

        expense_where,

        income_params,

        expense_params

    )

    conn.close()

    summary["month_name"] = first_day_previous_month.strftime("%B %Y")

    summary["insight"] = generate_smart_insight(summary)
    
    summary["badge"] = generate_monthly_badge(summary)

    return summary



def generate_monthly_badge(summary):

    # --------------------------------
    # Excellent Saver
    # --------------------------------

    if summary["savings_rate"] >= 30:

        return {

            "title": "🥇 Excellent Saver",

            "description":
            "You saved more than 30% of your income this month."

        }

    # --------------------------------
    # Healthy Finances
    # --------------------------------

    if summary["health_score"] >= 90:

        return {

            "title": "🏆 Financial Champion",

            "description":
            "Your financial health score exceeded 90."

        }

    # --------------------------------
    # Stayed Within Budget
    # --------------------------------

    if summary["remaining_budget"] >= 0:

        return {

            "title": "🎯 Budget Keeper",

            "description":
            "You stayed within your overall budget this month."

        }

    # --------------------------------
    # Default Badge
    # --------------------------------

    return {

        "title": "📈 Keep Going",

        "description":
        "Every month of tracking helps you improve your financial habits."

    }