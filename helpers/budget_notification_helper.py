import sqlite3
from datetime import datetime


def add_budget_notification(user_id, category, status, usage_percent):

    conn = sqlite3.connect("database/pennytracker.db")

    cursor = conn.cursor()

    cursor.execute("""
        SELECT status
        FROM budget_notifications
        WHERE user_id=?
        AND category=?
    """, (user_id, category))

    existing = cursor.fetchone()

    # -----------------------------
    # First notification
    # -----------------------------

    if existing is None:

        cursor.execute("""
            INSERT INTO budget_notifications(

                user_id,
                category,
                status,
                usage_percent,
                created_at

            )

            VALUES(?,?,?,?,?)

        """, (

            user_id,
            category,
            status,
            usage_percent,
            datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        ))

    # -----------------------------
    # Upgrade Warning → Exceeded
    # -----------------------------

    elif existing[0] == "warning" and status == "exceeded":

        cursor.execute("""
            UPDATE budget_notifications

            SET

                status=?,
                usage_percent=?,
                created_at=?,
                sent=0

            WHERE user_id=?
            AND category=?

        """, (

            "exceeded",
            usage_percent,
            datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            user_id,
            category

        ))

    conn.commit()

    conn.close()


def check_budget_notification(user_id, category):

    conn = sqlite3.connect("database/pennytracker.db")

    cursor = conn.cursor()

    # -----------------------------
    # Get Budget
    # -----------------------------

    cursor.execute("""
        SELECT budget_amount
        FROM budget
        WHERE user_id=?
        AND category=?
    """, (user_id, category))

    budget = cursor.fetchone()

    if not budget:

        conn.close()

        return

    budget_amount = budget[0]

    # -----------------------------
    # Get Total Expense
    # -----------------------------

    cursor.execute("""
        SELECT COALESCE(SUM(amount),0)
        FROM expense
        WHERE user_id=?
        AND category=?
    """, (user_id, category))

    total_expense = cursor.fetchone()[0]

    conn.close()

    usage = round((total_expense / budget_amount) * 100, 1)

    if usage >= 100:

        add_budget_notification(

            user_id,
            category,
            "exceeded",
            usage

        )

    elif usage >= 80:

        add_budget_notification(

            user_id,
            category,
            "warning",
            usage

        )


def get_pending_notifications(user_id):

    conn = sqlite3.connect("database/pennytracker.db")

    cursor = conn.cursor()

    cursor.execute("""
        SELECT

            category,
            status,
            usage_percent

        FROM budget_notifications

        WHERE user_id=?
        AND sent=0

        ORDER BY category

    """, (user_id,))

    notifications = cursor.fetchall()

    conn.close()

    return notifications


def mark_notifications_sent(user_id):

    conn = sqlite3.connect("database/pennytracker.db")

    cursor = conn.cursor()

    cursor.execute("""
        UPDATE budget_notifications

        SET sent=1

        WHERE user_id=?
    """, (user_id,))

    conn.commit()

    conn.close()