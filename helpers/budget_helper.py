from flask import (
    session,
    redirect,
    url_for
)

from database.db import get_db_connection
from helpers.filter_helper import build_budget_filter_conditions,get_budget_filter_label

from datetime import datetime

#ADD BUDGET

def add_budget_record(request):

    category = request.form["category"]
    budget_amount = request.form["budget_amount"]

    current_month = datetime.now().month
    current_year = datetime.now().year

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT id

        FROM budget

        WHERE

            user_id=%s
            AND category=%s
            AND budget_month=%s
            AND budget_year=%s
        """,

        (

            session["user_id"],
            category,
            current_month,
            current_year

        )
    )

    existing_budget = cursor.fetchone()

    if existing_budget:

        cursor.execute(
            """
            UPDATE budget

            SET budget_amount=%s

            WHERE

                user_id=%s
                AND category=%s
                AND budget_month=%s
                AND budget_year=%s
            """,

            (

                budget_amount,
                session["user_id"],
                category,
                current_month,
                current_year

            )
        )

    else:

        cursor.execute(
            """
            INSERT INTO budget(

                user_id,
                category,
                budget_amount,
                budget_month,
                budget_year

            )

            VALUES(%s,%s,%s,%s,%s)
            """,

            (

                session["user_id"],
                category,
                budget_amount,
                current_month,
                current_year

            )
        )

    conn.commit()
    conn.close()

    return redirect(url_for("budget"))


# EDIT BUDGET

def edit_budget_record(request):

    budget_id = request.form["id"]
    category = request.form["category"]
    budget_amount = request.form["budget_amount"]

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        UPDATE budget

        SET

            category=%s,
            budget_amount=%s

        WHERE

            id=%s
            AND user_id=%s
        """,

        (

            category,
            budget_amount,
            budget_id,
            session["user_id"]

        )
    )

    conn.commit()
    conn.close()

    return redirect(url_for("budget"))

# DELETE BUDGET

def delete_budget_record(budget_id):

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        DELETE FROM budget

        WHERE

            id=%s
            AND user_id=%s
        """,

        (

            budget_id,
            session["user_id"]

        )
    )

    conn.commit()
    conn.close()

    return redirect(url_for("budget"))

# INSIGHTS

def generate_budget_insight(cursor, user_id, month, year):

    cursor.execute(
        """
        SELECT

            COALESCE(SUM(amount),0) AS total_expense

        FROM expense

        WHERE

            user_id=%s
            AND EXTRACT(MONTH FROM date)=%s
            AND EXTRACT(YEAR FROM date)=%s
        """,

        (

            user_id,
            month,
            year

        )
    )

    total_expense = cursor.fetchone()["total_expense"]

    if total_expense == 0:

        return (
            "No expenses recorded this month. "
            "Start tracking to receive spending insights."
        )

    cursor.execute(
        """
        SELECT

            category,
            SUM(amount) AS total

        FROM expense

        WHERE

            user_id=%s
            AND EXTRACT(MONTH FROM date)=%s
            AND EXTRACT(YEAR FROM date)=%s

        GROUP BY category

        ORDER BY total DESC

        LIMIT 1
        """,

        (

            user_id,
            month,
            year

        )
    )

    result = cursor.fetchone()

    if not result:

        return (
            "Keep tracking your expenses "
            "to receive personalized insights."
        )

    top_category = result["category"]
    top_amount = result["total"]

    percentage = round((top_amount / total_expense) * 100)

    if percentage >= 60:

        return (
            f"{top_category} accounts for {percentage}% "
            "of your monthly spending. "
            "Reducing this category could significantly improve your finances."
        )

    messages = {

        "Food":
            "Food is your biggest expense this month. Cooking at home a few extra times could help reduce spending.",

        "Shopping":
            "Shopping is your largest expense. Review recent purchases before buying anything new.",

        "Travel":
            "Travel is your highest spending category. Planning trips in advance may help reduce costs.",

        "Bills":
            "Bills are taking the largest share of your expenses. Review subscriptions if possible.",

        "Health":
            "Health expenses are your biggest cost this month. Hopefully they're temporary.",

        "Education":
            "Education is your biggest investment this month. Learning today pays tomorrow."

    }

    return messages.get(

        top_category,

        f"{top_category} is your highest spending category this month. Keep monitoring your expenses."

    )


# NOTIFICATION

def check_budget_notification(user_id, category):

    from datetime import datetime

    current_month = datetime.now().month
    current_year = datetime.now().year

    conn = get_db_connection()
    cursor = conn.cursor()

    # -------------------------
    # Get Budget
    # -------------------------

    cursor.execute(
        """
        SELECT budget_amount

        FROM budget

        WHERE

            user_id=%s
            AND category=%s
            AND budget_month=%s
            AND budget_year=%s
        """,

        (
            user_id,
            category,
            current_month,
            current_year
        )
    )

    budget = cursor.fetchone()

    if not budget:

        conn.close()
        return None

    budget_amount = budget["budget_amount"]

    # -------------------------
    # Get Current Spending
    # -------------------------

    cursor.execute(
        """
        SELECT

            COALESCE(SUM(amount),0) AS spent

        FROM expense

        WHERE

            user_id=%s
            AND category=%s
            AND EXTRACT(MONTH FROM date)=%s
            AND EXTRACT(YEAR FROM date)=%s
        """,

        (
            user_id,
            category,
            current_month,
            current_year
        )
    )

    spent = cursor.fetchone()["spent"]

    conn.close()

    usage = 0

    if budget_amount > 0:

        usage = (spent / budget_amount) * 100

    # -------------------------
    # Notifications
    # -------------------------

    if usage >= 100:

        return (
            f"⚠️ Budget exceeded for {category}."
        )

    elif usage >= 80:

        return (
            f"⚠️ {category} budget is {round(usage)}% used."
        )

    return None

# BUDGET PAGE


def get_budget_page(user_id):

    conn = get_db_connection()
    cursor = conn.cursor()

    (
        budget_where,
        budget_params,
        filter_day,
        filter_month,
        filter_year,
        filter_start,
        filter_end

    ) = build_budget_filter_conditions(user_id)

    cursor.execute(
        f"""
        SELECT

            id,
            category,
            budget_amount,
            budget_month,
            budget_year

        FROM budget

        WHERE {budget_where}

        ORDER BY category
        """,
        budget_params
    )

    budget_rows = cursor.fetchall()

    budget_records = []

    for row in budget_rows:

        cursor.execute(
            """
            SELECT COALESCE(SUM(amount),0) AS spent

            FROM expense

            WHERE

                user_id=%s
                AND category=%s
                AND EXTRACT(MONTH FROM date)=%s
                AND EXTRACT(YEAR FROM date)=%s
            """,

            (

                user_id,
                row["category"],
                row["budget_month"],
                row["budget_year"]

            )
        )

        spent = cursor.fetchone()["spent"]

        remaining = row["budget_amount"] - spent

        usage = 0

        if row["budget_amount"] > 0:

            usage = round(
                (spent / row["budget_amount"]) * 100
            )

        budget_records.append({

            "id": row["id"],
            "category": row["category"],
            "budget": row["budget_amount"],
            "spent": spent,
            "remaining": remaining,
            "usage": usage,
            "progress_width": min(usage, 100)

        })

    current_filter = get_budget_filter_label(

        filter_day,
        filter_month,
        filter_year,
        filter_start,
        filter_end

    )

    

    today = datetime.now()

    budget_insight = generate_budget_insight(

    cursor,

    user_id,

    today.month,

    today.year

   )

    conn.close()

    return {

        "budget_records": budget_records,

        "current_filter": current_filter,

        "budget_insight": budget_insight

    }