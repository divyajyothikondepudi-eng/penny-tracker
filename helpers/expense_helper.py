from flask import (
    session,
    redirect,
    url_for
)

from database.db import get_db_connection
from helpers.common_helper import get_member_since
from helpers.filter_helper import (
    build_expense_filter_conditions,
    get_expense_filter_label
)
from helpers.budget_helper import check_budget_notification

# ADD EXPENSE

def add_expense_record(request):

    amount = request.form["amount"]
    category = request.form["category"]
    date = request.form["date"]
    description = request.form.get("description", "")

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        INSERT INTO expense(

            user_id,
            amount,
            category,
            description,
            date

        )

        VALUES(%s,%s,%s,%s,%s)
        """,

        (

            session["user_id"],
            amount,
            category,
            description,
            date

        )
    )

    conn.commit()
    conn.close()

    notification = check_budget_notification(
    session["user_id"],
    category
)

    # check_budget_notification(session["user_id"], category)

    return redirect(url_for("expense"))


# EDIT EXPENSE

def edit_expense_record(request):

    expense_id = request.form["id"]

    amount = request.form["amount"]
    category = request.form["category"]
    date = request.form["date"]
    description = request.form.get("description", "")
   
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        UPDATE expense

        SET

            amount=%s,
            category=%s,
            date=%s,
            description=%s

        WHERE

            id=%s
            AND user_id=%s
        """,

        (

            amount,
            category,
            date,
            description,
            expense_id,
            session["user_id"]

        )
    )

    conn.commit()
    conn.close()

    return redirect(url_for("expense"))

# DELETE EXPENSE

def delete_expense_record(expense_id):

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        DELETE FROM expense

        WHERE
            id=%s
            AND user_id=%s
        """,

        (
            expense_id,
            session["user_id"]
        )
    )

    conn.commit()
    conn.close()

    return redirect(url_for("expense"))


# EXPENSE PAGE

def get_expense_page(user_id):

    conn = get_db_connection()
    cursor = conn.cursor()

    (
        expense_where,
        expense_params,
        filter_day,
        filter_month,
        filter_year,
        filter_start,
        filter_end,
        filter_category

    ) = build_expense_filter_conditions(user_id)

    cursor.execute(
        f"""
        SELECT
            COALESCE(SUM(amount),0) AS total_expense

        FROM expense

        WHERE {expense_where}
        """,
        expense_params
    )

    total_expense = cursor.fetchone()["total_expense"]

    cursor.execute(
        f"""
        SELECT

            id,
            amount,
            category,
            date,
            description

        FROM expense

        WHERE {expense_where}

        ORDER BY date DESC,id DESC
        """,
        expense_params
    )

    expense_records = cursor.fetchall()

    member_since = get_member_since(
        cursor,
        user_id
    )

    current_filter = get_expense_filter_label(

        filter_day,
        filter_month,
        filter_year,
        filter_start,
        filter_end,
        filter_category

    )

    conn.close()

    return {

        "total_expense": total_expense,

        "expense_records": expense_records,

        "current_filter": current_filter,

        "member_since": member_since

    }