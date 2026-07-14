from apscheduler.schedulers.background import BackgroundScheduler

from helpers.notification_helper import send_daily_summary,send_evening_budget_report
import sqlite3
from helpers.notification_helper import send_monthly_report

scheduler = BackgroundScheduler()


def daily_summary_job(app):

    with app.app_context():

        conn = sqlite3.connect("database/pennytracker.db")

        cursor = conn.cursor()

        cursor.execute("""
            SELECT id
            FROM users
            WHERE daily_budget_email = 1
        """)

        users = cursor.fetchall()

        conn.close()

        for user in users:

            send_daily_summary(user[0])


def evening_budget_job(app):

    with app.app_context():

        conn = sqlite3.connect("database/pennytracker.db")

        cursor = conn.cursor()

        cursor.execute("""
            SELECT id
            FROM users
            WHERE evening_budget_email = 1
        """)

        users = cursor.fetchall()

        conn.close()

        for user in users:

            send_evening_budget_report(user[0])


def monthly_report_job(app):

    with app.app_context():

        conn = sqlite3.connect("database/pennytracker.db")

        cursor = conn.cursor()

        cursor.execute("""

            SELECT id

            FROM users

            WHERE monthly_report_email=1

        """)

        users = cursor.fetchall()

        conn.close()

        #print("Monthly Report Job Started")

        for user in users:

            send_monthly_report(user[0])

def start_scheduler(app):

    if scheduler.running:
        #print("Scheduler already running.")
        return

    scheduler.add_job(

        daily_summary_job,

        trigger="cron",

        hour=8,

        minute=0,

        id="daily_summary",

        args=[app],

        replace_existing=True

    )

    scheduler.add_job(

        evening_budget_job,

        trigger="cron",

        hour=20,

        minute=0,

        id="evening_budget_report",

        args=[app],

        replace_existing=True

    )

    scheduler.add_job(

        monthly_report_job,

        trigger="cron",

        hour=8,

        minute=0,


        id="monthly_report_test",

        args=[app],

        replace_existing=True

    )

    scheduler.start()

    #print("📅 Scheduler started successfully.")