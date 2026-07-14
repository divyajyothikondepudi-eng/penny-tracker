
import sqlite3
from helpers.finance_helper import (
    calculate_summary,
    get_user_summary,
    generate_smart_insight
)
from helpers.email_helper import send_email
from helpers.budget_notification_helper import (
    get_pending_notifications,
    mark_notifications_sent
)
from helpers.monthly_report_helper import get_monthly_summary

def send_daily_summary(user_id):

    conn = sqlite3.connect("database/pennytracker.db")

    cursor = conn.cursor()

    cursor.execute("""
    SELECT
        name,
        email,
        daily_budget_email
    FROM users
    WHERE id=?
    """, (user_id,))

    user = cursor.fetchone()

    conn.close()

    if not user:
        return

    user_name = user[0]
    receiver_email = user[1]
    daily_enabled = user[2]

    if daily_enabled == 0:
        return

    summary = get_user_summary(user_id)

    insight = generate_smart_insight(summary)

    send_email(
        receiver_email,
        "🌞 Your Daily Financial Summary",
        "emails/daily_summary.html",
        user_name=user_name,
        summary=summary,
        insight=insight
    )
def send_evening_budget_report(user_id):

    conn = sqlite3.connect("database/pennytracker.db")
    cursor = conn.cursor()

    cursor.execute("""
        SELECT
        name,
        email,
        evening_budget_email
        FROM users
        WHERE id=?
    """, (user_id,))

    user = cursor.fetchone()

    conn.close()


    if not user:
        return

    user_name = user[0]
    receiver_email = user[1]
    evening_enabled = user[2]


    if evening_enabled == 0:
        return

    notifications = get_pending_notifications(user_id)


    if not notifications:

        return

    warning_categories = []
    exceeded_categories = []

    for category, status, usage in notifications:

        if status == "warning":

            warning_categories.append({
                "category": category,
                "usage": usage
            })

        elif status == "exceeded":

            exceeded_categories.append({
                "category": category,
                "usage": usage
            })


    if not warning_categories and not exceeded_categories:
        return

    send_email(
        receiver_email,
        "🌙 Evening Budget Status",
        "emails/evening_budget_report.html",
        user_name=user_name,
        warning_categories=warning_categories,
        exceeded_categories=exceeded_categories
    )


    mark_notifications_sent(user_id)

def send_monthly_report(user_id):

    conn = sqlite3.connect("database/pennytracker.db")

    cursor = conn.cursor()

    cursor.execute("""
        SELECT

            name,
            email,
            monthly_report_email

        FROM users

        WHERE id=?

    """,(user_id,))

    user = cursor.fetchone()

    conn.close()

    if not user:
        return

    user_name = user[0]

    receiver_email = user[1]

    monthly_enabled = user[2]

    if monthly_enabled == 0:
        return

    summary = get_monthly_summary(user_id)

    send_email(

        receiver_email,

        f"📅 Monthly Financial Report - {summary['month_name']}",

        "emails/monthly_report.html",

        user_name=user_name,

        summary=summary

    )

    #print("✅ Monthly report sent to", receiver_email)