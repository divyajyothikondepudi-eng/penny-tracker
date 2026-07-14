from database.db import get_db_connection

from datetime import datetime

# TOTAL INCOME

def get_total_income(cursor, user_id, month, year):

    cursor.execute(
        """
        SELECT
            COALESCE(SUM(amount),0)

        FROM income

        WHERE user_id=%s

        AND EXTRACT(MONTH FROM date)=%s

        AND EXTRACT(YEAR FROM date)=%s
        """,

        (
            user_id,
            month,
            year
        )

    )

    return cursor.fetchone()["coalesce"]

# TOTAL EXPENSE 

def get_total_expense(cursor, user_id, month, year):

    cursor.execute(
        """
        SELECT
            COALESCE(SUM(amount),0)

        FROM expense

        WHERE user_id=%s

        AND EXTRACT(MONTH FROM date)=%s

        AND EXTRACT(YEAR FROM date)=%s
        """,

        (
            user_id,
            month,
            year
        )

    )

    return cursor.fetchone()["coalesce"]

# BUDGET SUMMARY

def get_budget_summary(
    cursor,
    user_id,
    current_month,
    current_year,
    total_expense
):

    cursor.execute(
        """
        SELECT
            category,
            budget_amount

        FROM budget

        WHERE user_id=%s
        AND budget_month=%s
        AND budget_year=%s
        """,

        (
            user_id,
            current_month,
            current_year
        )
    )

    budgets = cursor.fetchall()

    total_budget = 0

    safe_count = 0
    warning_count = 0
    exceeded_count = 0

    for budget in budgets:

        category = budget["category"]
        budget_amount = budget["budget_amount"]

        total_budget += budget_amount

        cursor.execute(
            """
            SELECT
                COALESCE(SUM(amount),0) AS spent

            FROM expense

            WHERE user_id=%s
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

        usage = 0

        if budget_amount > 0:
            usage = (spent / budget_amount) * 100

        if usage < 80:
            safe_count += 1

        elif usage < 100:
            warning_count += 1

        else:
            exceeded_count += 1

    budget_left = total_budget - total_expense

    return (
        budget_left,
        safe_count,
        warning_count,
        exceeded_count
    )


# RECENT TRANSACTIONS

def get_recent_transactions(cursor, user_id):

    cursor.execute(
        """
        SELECT
            date,
            'Income' AS type,
            source AS title,
            amount

        FROM income

        WHERE user_id=%s
        """,

        (user_id,)
    )

    income_records = cursor.fetchall()

    cursor.execute(
        """
        SELECT
            date,
            'Expense' AS type,
            category AS title,
            amount

        FROM expense

        WHERE user_id=%s
        """,

        (user_id,)
    )

    expense_records = cursor.fetchall()

    recent_records = income_records + expense_records
    

    recent_records.sort(
        key=lambda x: x["date"],
        reverse=True
    )

    return recent_records[:5]


# DASHBOARD


def get_dashboard_data(user_id):

    current_month = datetime.now().month
    current_year = datetime.now().year

    conn = get_db_connection()
    cursor = conn.cursor()

    total_income = get_total_income(
        cursor,
        user_id,
        current_month,
        current_year
    )

    total_expense = get_total_expense(
        cursor,
        user_id,
        current_month,
        current_year
    )

    (
        budget_left,
        safe_count,
        warning_count,
        exceeded_count
    ) = get_budget_summary(
        cursor,
        user_id,
        current_month,
        current_year,
        total_expense
    )

    recent_records = get_recent_transactions(
        cursor,
        user_id
    )

    conn.close()

    return {

        "balance": total_income - total_expense,

        "total_income": total_income,

        "total_expense": total_expense,

        "budget_left": budget_left,

        "safe_count": safe_count,

        "warning_count": warning_count,

        "exceeded_count": exceeded_count,

        "recent_records": recent_records

    }