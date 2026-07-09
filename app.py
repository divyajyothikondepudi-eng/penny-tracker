from flask import Flask, render_template, request, session, redirect, url_for
import sqlite3
from openpyxl import Workbook
import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import tempfile
import os

from reportlab.platypus import Image, PageBreak

from reportlab.lib.pagesizes import A4

from io import BytesIO

from reportlab.lib import colors

from reportlab.lib.styles import getSampleStyleSheet

from reportlab.lib.enums import TA_CENTER

from reportlab.lib.units import inch

from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle
)

from reportlab.pdfbase.pdfmetrics import stringWidth
from helpers.scheduler import start_scheduler
from flask import has_request_context
from helpers.budget_notification_helper import add_budget_notification,check_budget_notification

app = Flask(__name__)

app.secret_key = "pennytracker_secret_key"

# Home Page
@app.route("/")
def home():
    return render_template(
        "index.html"
    )

from datetime import datetime


# Register User
@app.route("/register", methods=["POST"])
def register():

    name = request.form["name"]
    email = request.form["email"]
    password = request.form["password"]
    confirm_password = request.form["confirm_password"]

    if password != confirm_password:
        return "Passwords do not match"

    created_at = datetime.now().strftime("%Y-%m-%d")

    conn = sqlite3.connect("database/pennytracker.db")

    cursor = conn.cursor()

    cursor.execute("SELECT id FROM users WHERE email=?", (email,))

    existing_user = cursor.fetchone()

    if existing_user:
        conn.close()
        return render_template(
        "index.html",
        toast_message="An account with this email already exists.",
        toast_type="error"
        )

    cursor.execute("""
    INSERT INTO users(
    name,
    email,
    password,
    created_at
    )
     VALUES(?,?,?,?)
    """, (name, email, password, created_at))

    conn.commit()

    user_id = cursor.lastrowid

    conn.close()

    session["user_id"] = user_id
    session["user_name"] = name

    return redirect(url_for("dashboard"))


# login 
@app.route("/login", methods=["POST"])
def login():

    email = request.form["email"]
    password = request.form["password"]

    conn = sqlite3.connect("database/pennytracker.db")

    cursor = conn.cursor()

    cursor.execute("""
        SELECT *
        FROM users
        WHERE email=? AND password=?
    """, (email, password))

    user = cursor.fetchone()

    conn.close()

    if user:

        session["user_id"] = user[0]
        session["user_name"] = user[1]

        return redirect(url_for("dashboard"))

    return "Invalid Email or Password"
# =========================
# DASHBOARD
# =========================
@app.route("/dashboard")
def dashboard():

    if "user_id" not in session:
        return redirect(url_for("home"))

    conn = sqlite3.connect("database/pennytracker.db")
    cursor = conn.cursor()

    user_id = session["user_id"]

    # =========================
    # CURRENT MONTH
    # =========================

    current_month = datetime.now().month
    current_year = datetime.now().year

    month_string = f"{current_month:02d}"
    year_string = str(current_year)

    # =========================
    # TOTAL INCOME (CURRENT MONTH)
    # =========================

    cursor.execute("""
        SELECT COALESCE(SUM(amount),0)
        FROM income
        WHERE user_id=?
        AND strftime('%m', date)=?
        AND strftime('%Y', date)=?
    """, (
        user_id,
        month_string,
        year_string
    ))

    total_income = cursor.fetchone()[0]

    # =========================
    # TOTAL EXPENSE (CURRENT MONTH)
    # =========================

    cursor.execute("""
        SELECT COALESCE(SUM(amount),0)
        FROM expense
        WHERE user_id=?
        AND strftime('%m', date)=?
        AND strftime('%Y', date)=?
    """, (
        user_id,
        month_string,
        year_string
    ))

    total_expense = cursor.fetchone()[0]

    # =========================
    # BALANCE
    # =========================

    balance = total_income - total_expense

    # =========================
    # CURRENT MONTH BUDGETS
    # =========================

    cursor.execute("""
        SELECT
            category,
            budget_amount
        FROM budget
        WHERE user_id=?
        AND budget_month=?
        AND budget_year=?
    """, (
        user_id,
        current_month,
        current_year
    ))

    budgets = cursor.fetchall()

    total_budget = 0

    safe_count = 0
    warning_count = 0
    exceeded_count = 0

    for category, budget_amount in budgets:

        total_budget += budget_amount

        cursor.execute("""
            SELECT COALESCE(SUM(amount),0)
            FROM expense
            WHERE user_id=?
            AND category=?
            AND strftime('%m', date)=?
            AND strftime('%Y', date)=?
        """, (
            user_id,
            category,
            month_string,
            year_string
        ))

        spent = cursor.fetchone()[0]

        usage = 0

        if budget_amount > 0:
            usage = (spent / budget_amount) * 100

        if usage < 80:

            safe_count += 1

        elif usage < 100:

            warning_count += 1

        else:

            exceeded_count += 1

    # =========================
    # BUDGET REMAINING
    # =========================

    budget_left = total_budget - total_expense

    # =========================
    # RECENT INCOME
    # =========================

    cursor.execute("""
        SELECT
            date,
            'Income',
            source,
            amount
        FROM income
        WHERE user_id=?
    """, (user_id,))

    income_records = cursor.fetchall()

    # =========================
    # RECENT EXPENSE
    # =========================

    cursor.execute("""
        SELECT
            date,
            'Expense',
            category,
            amount
        FROM expense
        WHERE user_id=?
    """, (user_id,))

    expense_records = cursor.fetchall()

    # =========================
    # MERGE & SORT
    # =========================

    recent_records = income_records + expense_records

    recent_records.sort(
        key=lambda x: x[0],
        reverse=True
    )

    recent_records = recent_records[:5]

    conn.close()

    return render_template(

        "dashboard.html",

        balance=balance,

        total_income=total_income,

        total_expense=total_expense,

        budget_left=budget_left,

        safe_count=safe_count,

        warning_count=warning_count,

        exceeded_count=exceeded_count,

        recent_records=recent_records

    )


# =====================================
# MEMBER SINCE YEAR
# =====================================

def get_member_since(cursor, user_id):

    from datetime import datetime

    cursor.execute("""
        SELECT strftime('%Y', created_at)
        FROM users
        WHERE id=?
    """, (user_id,))

    result = cursor.fetchone()

    if result and result[0]:

        return int(result[0])

    # Safety fallback
    return datetime.now().year

def build_income_filter_conditions(user_id):

    from datetime import datetime

    filter_day = request.args.get("day")
    filter_month = request.args.get("month")
    filter_year = request.args.get("year")
    filter_start = request.args.get("start")
    filter_end = request.args.get("end")
    filter_source = request.args.get("source")

    current_year = datetime.now().year
    current_month = datetime.now().month

    conditions = ["user_id=?"]
    params = [user_id]

    # ----------------------------
    # Date Filters
    # ----------------------------

    if filter_start and filter_end:

        conditions.append("date BETWEEN ? AND ?")
        params.extend([filter_start, filter_end])

    elif filter_day:

        conditions.append("date=?")
        params.append(filter_day)

    elif filter_month:

        if not filter_year:
            filter_year = current_year

        conditions.append("strftime('%m',date)=?")
        conditions.append("strftime('%Y',date)=?")

        params.append(f"{int(filter_month):02d}")
        params.append(str(filter_year))

    elif filter_year:

        conditions.append("strftime('%Y',date)=?")
        params.append(str(filter_year))

    else:

        conditions.append("strftime('%m',date)=?")
        conditions.append("strftime('%Y',date)=?")

        params.append(f"{current_month:02d}")
        params.append(str(current_year))

    # ----------------------------
    # Source Filter
    # ----------------------------

    if filter_source:

        conditions.append("source=?")
        params.append(filter_source)

    where_clause = " AND ".join(conditions)

    return (
        where_clause,
        params,
        filter_day,
        filter_month,
        filter_year,
        filter_start,
        filter_end,
        filter_source
    )


def get_income_filter_label(

    filter_day,
    filter_month,
    filter_year,
    filter_start,
    filter_end,
    filter_source

):

    from calendar import month_name
    from datetime import datetime

    current_year = datetime.now().year
    current_month = datetime.now().month

    if filter_start and filter_end:

        label = f"{filter_start} → {filter_end}"

    elif filter_day:

        label = filter_day

    elif filter_month:

        year = filter_year if filter_year else current_year
        label = f"{month_name[int(filter_month)]} {year}"

    elif filter_year:

        label = str(filter_year)

    else:

        label = f"{month_name[current_month]} {current_year}"

    if filter_source:

        label += f" • {filter_source}"

    return f"Showing: {label}"


# =========================
# INCOME PAGE
# =========================
@app.route("/income")
def income():

    if "user_id" not in session:
        return redirect(url_for("home"))

    conn = sqlite3.connect("database/pennytracker.db")
    cursor = conn.cursor()


    (
        income_where,
        income_params,
        filter_day,
        filter_month,
        filter_year,
        filter_start,
        filter_end,
        filter_source

    ) = build_income_filter_conditions(session["user_id"])

    # =========================
    # TOTAL INCOME
    # =========================

    cursor.execute(f"""
        SELECT COALESCE(SUM(amount),0)
        FROM income
        WHERE {income_where}
    """, income_params)

    total_income = cursor.fetchone()[0]

    # =========================
    # INCOME RECORDS
    # =========================

    cursor.execute(f"""
        SELECT
            id,
            amount,
            source,
            date,
            description
        FROM income
        WHERE {income_where}
        ORDER BY date DESC,id DESC
    """, income_params)

    income_records = cursor.fetchall()
    member_since = get_member_since(
    cursor,
    session["user_id"]
)

    # =========================
    # CURRENT FILTER LABEL
    # =========================

    current_filter = get_income_filter_label(

        filter_day,
        filter_month,
        filter_year,
        filter_start,
        filter_end,
        filter_source

    )

    conn.close()

    return render_template(

        "income.html",

        total_income=total_income,
        income_records=income_records,
        current_filter=current_filter,
        member_since=member_since

    )
# =========================
# ADD INCOME
# =========================
@app.route("/add_income", methods=["POST"])
def add_income():

    if "user_id" not in session:
        return redirect(url_for("home"))

    amount = request.form["amount"]
    source = request.form["source"]
    date = request.form["date"]

    # optional field (IMPORTANT FIX)
    description = request.form.get("description", "")

    conn = sqlite3.connect("database/pennytracker.db")
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO income(
            user_id,
            amount,
            source,
            description,
            date
        )
        VALUES(?,?,?,?,?)
    """, (
        session["user_id"],
        amount,
        source,
        description,
        date
    ))

    conn.commit()
    conn.close()

    return redirect(url_for("income"))


# =========================
# DELETE INCOME
# =========================
@app.route("/delete_income/<int:id>")
def delete_income(id):

    if "user_id" not in session:
        return redirect(url_for("home"))

    conn = sqlite3.connect("database/pennytracker.db")
    cursor = conn.cursor()

    cursor.execute("""
        DELETE FROM income
        WHERE id=?
    """, (id,))

    conn.commit()
    conn.close()

    return redirect(url_for("income"))
# EDIT INCOME
@app.route("/edit_income", methods=["POST"])
def edit_income():

    if "user_id" not in session:
        return redirect(url_for("home"))

    income_id = request.form["id"]
    amount = request.form["amount"]
    source = request.form["source"]
    date = request.form["date"]
    description = request.form.get("description", "")

    conn = sqlite3.connect("database/pennytracker.db")
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE income
        SET amount = ?,
            source = ?,
            date = ?,
            description = ?
        WHERE id = ? AND user_id = ?
    """, (amount, source, date, description, income_id, session["user_id"]))

    conn.commit()
    conn.close()

    return redirect(url_for("income"))

#EXPENSE FILTER

def build_expense_filter_conditions(user_id):

    from datetime import datetime

    filter_day = request.args.get("day")
    filter_month = request.args.get("month")
    filter_year = request.args.get("year")
    filter_start = request.args.get("start")
    filter_end = request.args.get("end")
    filter_category = request.args.get("category")

    current_year = datetime.now().year
    current_month = datetime.now().month

    conditions = ["user_id=?"]
    params = [user_id]

    # ----------------------------
    # Date Filters
    # ----------------------------

    if filter_start and filter_end:

        conditions.append("date BETWEEN ? AND ?")
        params.extend([filter_start, filter_end])

    elif filter_day:

        conditions.append("date=?")
        params.append(filter_day)

    elif filter_month:

        if not filter_year:
            filter_year = current_year

        conditions.append("strftime('%m',date)=?")
        conditions.append("strftime('%Y',date)=?")

        params.append(f"{int(filter_month):02d}")
        params.append(str(filter_year))

    elif filter_year:

        conditions.append("strftime('%Y',date)=?")
        params.append(str(filter_year))

    else:

        conditions.append("strftime('%m',date)=?")
        conditions.append("strftime('%Y',date)=?")

        params.append(f"{current_month:02d}")
        params.append(str(current_year))

    # ----------------------------
    # Category Filter
    # ----------------------------

    if filter_category:

        conditions.append("category=?")
        params.append(filter_category)

    where_clause = " AND ".join(conditions)

    return (

        where_clause,
        params,
        filter_day,
        filter_month,
        filter_year,
        filter_start,
        filter_end,
        filter_category

    )

#SHOWING EXPENSE MESSAGE
def get_expense_filter_label(

    filter_day,
    filter_month,
    filter_year,
    filter_start,
    filter_end,
    filter_category

):

    from calendar import month_name
    from datetime import datetime

    current_year = datetime.now().year
    current_month = datetime.now().month

    if filter_start and filter_end:

        label = f"{filter_start} → {filter_end}"

    elif filter_day:

        label = filter_day

    elif filter_month:

        year = filter_year if filter_year else current_year

        label = f"{month_name[int(filter_month)]} {year}"

    elif filter_year:

        label = str(filter_year)

    else:

        label = f"{month_name[current_month]} {current_year}"

    if filter_category:

        label += f" • {filter_category}"

    return f"Showing: {label}"

# =========================
# EXPENSE PAGE
# =========================
@app.route("/expense")
def expense():

    if "user_id" not in session:
        return redirect(url_for("home"))

    conn = sqlite3.connect("database/pennytracker.db")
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

    ) = build_expense_filter_conditions(session["user_id"])

    # =========================
    # TOTAL EXPENSE
    # =========================

    cursor.execute(f"""
        SELECT COALESCE(SUM(amount),0)
        FROM expense
        WHERE {expense_where}
    """, expense_params)

    total_expense = cursor.fetchone()[0]

    # =========================
    # EXPENSE RECORDS
    # =========================

    cursor.execute(f"""
        SELECT
            id,
            amount,
            category,
            date,
            description
        FROM expense
        WHERE {expense_where}
        ORDER BY date DESC,id DESC
    """, expense_params)

    expense_records = cursor.fetchall()

    # =========================
    # MEMBER SINCE
    # =========================

    member_since = get_member_since(
        cursor,
        session["user_id"]
    )

    # =========================
    # CURRENT FILTER LABEL
    # =========================

    current_filter = get_expense_filter_label(

        filter_day,
        filter_month,
        filter_year,
        filter_start,
        filter_end,
        filter_category

    )

    conn.close()

    return render_template(

        "expense.html",

        total_expense=total_expense,
        expense_records=expense_records,
        current_filter=current_filter,
        member_since=member_since

    )

# =========================
# ADD EXPENSE
# =========================
@app.route("/add_expense", methods=["POST"])
def add_expense():

    if "user_id" not in session:
        return redirect(url_for("home"))

    amount = request.form["amount"]
    category = request.form["category"]
    date = request.form["date"]
    description = request.form.get("description", "")

    conn = sqlite3.connect("database/pennytracker.db")
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO expense(
            user_id,
            amount,
            category,
            description,
            date
        )
        VALUES(?,?,?,?,?)
    """, (
        session["user_id"],
        amount,
        category,
        description,
        date
    ))

    conn.commit()
    check_budget_notification(

    session["user_id"],

    category

    )
    conn.close()

    return redirect(url_for("expense"))


# =========================
# EDIT EXPENSE
# =========================
@app.route("/edit_expense", methods=["POST"])
def edit_expense():

    if "user_id" not in session:
        return redirect(url_for("home"))

    expense_id = request.form["id"]
    amount = request.form["amount"]
    category = request.form["category"]
    date = request.form["date"]
    description = request.form.get("description", "")

    conn = sqlite3.connect("database/pennytracker.db")
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE expense
        SET amount=?,
            category=?,
            date=?,
            description=?
        WHERE id=? AND user_id=?
    """, (
        amount,
        category,
        date,
        description,
        expense_id,
        session["user_id"]
    ))

    conn.commit()
    conn.close()

    return redirect(url_for("expense"))


# =========================
# DELETE EXPENSE
# =========================
@app.route("/delete_expense/<int:id>")
def delete_expense(id):

    if "user_id" not in session:
        return redirect(url_for("home"))

    conn = sqlite3.connect("database/pennytracker.db")
    cursor = conn.cursor()

    cursor.execute("""
        DELETE FROM expense
        WHERE id=?
    """, (id,))

    conn.commit()
    conn.close()

    return redirect(url_for("expense"))

#BUDGET INSIGHTS

def generate_budget_insight(cursor, user_id, current_month, current_year):

    # Total expense
    cursor.execute("""
        SELECT COALESCE(SUM(amount),0)
        FROM expense
        WHERE user_id=?
        AND strftime('%m',date)=?
        AND strftime('%Y',date)=?
    """, (
        user_id,
        f"{current_month:02d}",
        str(current_year)
    ))

    total_expense = cursor.fetchone()[0]

    if total_expense == 0:

        return "No expenses recorded this month. Start tracking to receive spending insights."

    # Top spending category
    cursor.execute("""
        SELECT
            category,
            SUM(amount) AS total
        FROM expense
        WHERE user_id=?
        AND strftime('%m',date)=?
        AND strftime('%Y',date)=?
        GROUP BY category
        ORDER BY total DESC
        LIMIT 1
    """, (
        user_id,
        f"{current_month:02d}",
        str(current_year)
    ))

    result = cursor.fetchone()

    if not result:

        return "Keep tracking your expenses to receive personalized insights."

    top_category = result[0]
    top_amount = result[1]

    percentage = round((top_amount / total_expense) * 100)

    if percentage >= 60:

        return (
            f"{top_category} accounts for {percentage}% of your monthly spending. "
            "Reducing this category could significantly improve your finances."
        )

    if top_category == "Food":

        return (
            "Food is your biggest expense this month. "
            "Cooking at home a few extra times could help reduce spending."
        )

    elif top_category == "Shopping":

        return (
            "Shopping is your largest expense. "
            "Review recent purchases before buying anything new."
        )

    elif top_category == "Travel":

        return (
            "Travel is your highest spending category. "
            "Planning trips in advance may help reduce costs."
        )

    elif top_category == "Entertainment":

        return (
            "Entertainment spending is leading this month. "
            "Setting a weekly limit could help control expenses."
        )

    elif top_category == "Bills":

        return (
            "Bills are taking the largest share of your expenses. "
            "Review subscriptions or recurring payments if possible."
        )

    elif top_category == "Health":

        return (
            "Health expenses are your biggest cost this month. "
            "Hopefully they're planned and temporary."
        )

    elif top_category == "Education":

        return (
            "Education is your biggest investment this month. "
            "Learning today can pay off in the future."
        )

    return (
        f"{top_category} is your highest spending category this month. "
        "Keep monitoring your expenses regularly."
    )
# =========================
# BUDGET PAGE
# =========================
from datetime import datetime

@app.route("/budget")
def budget():

    if "user_id" not in session:
        return redirect(url_for("home"))

    current_month = datetime.now().month
    current_year = datetime.now().year

    conn = sqlite3.connect("database/pennytracker.db")
    cursor = conn.cursor()

    # -----------------------------
    # Current Month Budgets Only
    # -----------------------------

    cursor.execute("""
        SELECT

            id,
            category,
            budget_amount

        FROM budget

        WHERE
            user_id=?
            AND budget_month=?
            AND budget_year=?

        ORDER BY category

    """, (

        session["user_id"],
        current_month,
        current_year

    ))

    budget_rows = cursor.fetchall()

    budget_records = []

    for row in budget_rows:

        budget_id = row[0]
        category = row[1]
        budget_amount = row[2]

        # -----------------------------
        # Current Month Expense
        # -----------------------------

        cursor.execute("""
            SELECT COALESCE(SUM(amount),0)

            FROM expense

            WHERE
                user_id=?
                AND category=?
                AND strftime('%m', date)=?
                AND strftime('%Y', date)=?

        """, (

            session["user_id"],
            category,
            f"{current_month:02d}",
            str(current_year)

        ))

        spent = cursor.fetchone()[0]

        remaining = budget_amount - spent

        if budget_amount > 0:

            usage = round((spent / budget_amount) * 100)

        else:

            usage = 0

        budget_records.append({

            "id": budget_id,
            "category": category,
            "budget": budget_amount,
            "spent": spent,
            "remaining": remaining,
            "usage": usage,
            "progress_width": min(usage, 100)

        })
    budget_insight = generate_budget_insight(

    cursor,
    session["user_id"],
    current_month,
    current_year

    )

    conn.close()

    return render_template(

        "budget.html",

        budget_records=budget_records,
        budget_insight=budget_insight

    )
# =========================
# ADD BUDGET
# =========================
from datetime import datetime

@app.route("/add_budget", methods=["POST"])
def add_budget():

    if "user_id" not in session:
        return redirect(url_for("home"))

    category = request.form["category"]
    budget_amount = request.form["budget_amount"]

    # -----------------------------
    # Current Month & Year
    # -----------------------------

    current_month = datetime.now().month
    current_year = datetime.now().year

    conn = sqlite3.connect("database/pennytracker.db")
    cursor = conn.cursor()

    # -----------------------------
    # Check if this month's budget exists
    # -----------------------------

    cursor.execute("""
        SELECT id
        FROM budget
        WHERE
            user_id=?
            AND category=?
            AND budget_month=?
            AND budget_year=?
    """, (

        session["user_id"],
        category,
        current_month,
        current_year

    ))

    existing_budget = cursor.fetchone()

    # -----------------------------
    # UPDATE
    # -----------------------------

    if existing_budget:

        cursor.execute("""
            UPDATE budget

            SET budget_amount=?

            WHERE
                user_id=?
                AND category=?
                AND budget_month=?
                AND budget_year=?
        """, (

            budget_amount,
            session["user_id"],
            category,
            current_month,
            current_year

        ))

    # -----------------------------
    # INSERT
    # -----------------------------

    else:

        cursor.execute("""
            INSERT INTO budget(

                user_id,
                category,
                budget_amount,
                budget_month,
                budget_year

            )

            VALUES(?,?,?,?,?)

        """, (

            session["user_id"],
            category,
            budget_amount,
            current_month,
            current_year

        ))

    conn.commit()
    conn.close()

    return redirect(url_for("budget"))
# =========================
# EDIT BUDGET
# =========================
@app.route("/edit_budget", methods=["POST"])
def edit_budget():

    if "user_id" not in session:
        return redirect(url_for("home"))

    budget_id = request.form["id"]
    category = request.form["category"]
    budget_amount = request.form["budget_amount"]

    conn = sqlite3.connect("database/pennytracker.db")
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE budget
        SET category=?,
            budget_amount=?
        WHERE id=?
        AND user_id=?
    """,
    (
        category,
        budget_amount,
        budget_id,
        session["user_id"]
    ))

    conn.commit()
    conn.close()

    return redirect(url_for("budget"))
# =========================
# DELETE BUDGET
# =========================
@app.route("/delete_budget/<int:id>")
def delete_budget(id):

    if "user_id" not in session:
        return redirect(url_for("home"))

    conn = sqlite3.connect("database/pennytracker.db")
    cursor = conn.cursor()

    cursor.execute("""
        DELETE FROM budget
        WHERE id=?
        AND user_id=?
    """,
    (
        id,
        session["user_id"]
    ))

    conn.commit()
    conn.close()

    return redirect(url_for("budget"))

#filters in budget

def build_budget_filter_conditions(user_id):

    from datetime import datetime

    filter_day = request.args.get("day")
    filter_month = request.args.get("month")
    filter_year = request.args.get("year")
    filter_start = request.args.get("start")
    filter_end = request.args.get("end")

    current_year = datetime.now().year
    current_month = datetime.now().month

    conditions = ["user_id=?"]
    params = [user_id]

    # Budget is monthly, so day/custom use month & year

    if filter_start and filter_end:

        start = datetime.strptime(filter_start, "%Y-%m-%d")
        end = datetime.strptime(filter_end, "%Y-%m-%d")

        conditions.append(
            "(budget_year > ? OR (budget_year=? AND budget_month>=?))"
        )

        params.extend([
            start.year,
            start.year,
            start.month
        ])

        conditions.append(
            "(budget_year < ? OR (budget_year=? AND budget_month<=?))"
        )

        params.extend([
            end.year,
            end.year,
            end.month
        ])

    elif filter_day:

        d = datetime.strptime(filter_day,"%Y-%m-%d")

        conditions.append("budget_month=?")
        conditions.append("budget_year=?")

        params.extend([
            d.month,
            d.year
        ])

    elif filter_month:

        if not filter_year:
            filter_year = current_year

        conditions.append("budget_month=?")
        conditions.append("budget_year=?")

        params.extend([
            int(filter_month),
            int(filter_year)
        ])

    elif filter_year:

        conditions.append("budget_year=?")
        params.append(int(filter_year))

    else:

        conditions.append("budget_month=?")
        conditions.append("budget_year=?")

        params.extend([
            current_month,
            current_year
        ])

    return " AND ".join(conditions), params

# Profile Page

@app.route("/profile")
def profile():

    if "user_id" not in session:
        return redirect(url_for("home"))

    conn = sqlite3.connect("database/pennytracker.db")

    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            name,
            email,
            profile_image,
            created_at
        FROM users
        WHERE id=?
    """, (session["user_id"],))

    user = cursor.fetchone()

    conn.close()
    initials = ""
    for word in user[0].split():
        initials += word[0].upper()
    initials = initials[:2]

    return render_template(
        "profile.html",
        name=user[0],
        email=user[1],
        profile_image=user[2],
        created_at=user[3],
        initials=initials,
        
    )
from datetime import datetime


# Using names, Emails

@app.context_processor
def inject_user():

    if not has_request_context():
        return {}

    if "user_id" not in session:
        return {}

    conn = sqlite3.connect("database/pennytracker.db")

    cursor = conn.cursor()

    cursor.execute("""
    SELECT
    name,
    email,
    profile_image,
    created_at,
    daily_budget_email,
    evening_budget_email,
    monthly_report_email
    FROM users
    WHERE id=?
    """, (session["user_id"],))

    user = cursor.fetchone()

    conn.close()

    if not user:
        return {}

    initials = ""

    for word in user[0].split():

        initials += word[0].upper()

    initials = initials[:2]

    colors = [
        "#4F46E5",
        "#10B981",
        "#F59E0B",
        "#EF4444",
        "#8B5CF6",
        "#06B6D4"
    ]

    avatar_color = colors[session["user_id"] % len(colors)]

    return {
        "user_name": user[0],
        "user_email": user[1],
        "user_profile_image": user[2],
        "user_created_at": user[3],
        "user_initials": initials,
        "avatar_color": avatar_color,
        "daily_budget_email": user[4],
        "evening_budget_email": user[5],
        "monthly_report_email": user[6],
    }
#UPLOAD PHOTO 
import os

from werkzeug.utils import secure_filename

@app.route("/upload_profile_image", methods=["POST"])
def upload_profile_image():

    if "user_id" not in session:
        return redirect("/login")

    image = request.files["profile_image"]

    if image.filename == "":
        return redirect("/dashboard")

    filename = secure_filename(image.filename)
    allowed_extensions = ["jpg", "jpeg", "png"]
    if "." not in filename:
        return redirect("/dashboard")

    extension = filename.rsplit(".", 1)[1].lower()

    new_filename = f"user_{session['user_id']}.{extension}"

    image_path = os.path.join(
        "static",
        "uploads",
        "profile_images",
        new_filename
    )

    image.save(image_path)

    conn = sqlite3.connect(
        "database/pennytracker.db"
    )

    cursor = conn.cursor()

    cursor.execute("""
        UPDATE users
        SET profile_image = ?
        WHERE id = ?
    """, (
        image_path,
        session["user_id"]
    ))

    conn.commit()
    conn.close()

    return redirect("/dashboard")

#UPLOAD PHOTO
@app.route("/update_profile", methods=["POST"])
def update_profile():

    if "user_id" not in session:
        return redirect("/login")

    name = request.form["name"].strip()

    conn = sqlite3.connect("database/pennytracker.db")
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE users
        SET name = ?
        WHERE id = ?
    """, (
        name,
        session["user_id"]
    ))

    conn.commit()
    conn.close()

    return redirect("/dashboard")

#REMOVE PHOTO


@app.route("/remove_profile_image", methods=["POST"])
def remove_profile_image():

    if "user_id" not in session:
        return redirect("/login")

    conn = sqlite3.connect("database/pennytracker.db")
    cursor = conn.cursor()

    cursor.execute("""
        SELECT profile_image
        FROM users
        WHERE id=?
    """, (session["user_id"],))

    user = cursor.fetchone()

    if user and user[0]:

        image_path = user[0]

        if os.path.exists(image_path):
            os.remove(image_path)

    cursor.execute("""
        UPDATE users
        SET profile_image=NULL
        WHERE id=?
    """, (session["user_id"],))

    conn.commit()
    conn.close()

    return redirect("/dashboard")

#NOTIFICATION

@app.route("/save_notifications", methods=["POST"])
def save_notifications():

    if "user_id" not in session:
        return redirect("/login")

    daily_budget = 1 if request.form.get("daily_budget_email") else 0

    evening_budget = 1 if request.form.get("evening_budget_email") else 0

    monthly_report = 1 if request.form.get("monthly_report_email") else 0

    conn = sqlite3.connect("database/pennytracker.db")

    cursor = conn.cursor()

    cursor.execute("""
    UPDATE users
    SET
    daily_budget_email=?,
    evening_budget_email=?,
    monthly_report_email=?
    WHERE id=?
    """,
    (
    daily_budget,
    evening_budget,
    monthly_report,
    session["user_id"]
    ))

    conn.commit()

    conn.close()

    return redirect("/dashboard")

#CHANGE PASSWORD(SECURITY)

@app.route("/change_password", methods=["POST"])
def change_password():

    if "user_id" not in session:
        return redirect("/login")

    current_password = request.form["current_password"]
    new_password = request.form["new_password"]
    confirm_password = request.form["confirm_password"]

    if new_password != confirm_password:
        return "New passwords do not match"

    conn = sqlite3.connect("database/pennytracker.db")

    cursor = conn.cursor()

    cursor.execute("""
        SELECT password
        FROM users
        WHERE id=?
    """, (session["user_id"],))

    user = cursor.fetchone()

    if not user:
        conn.close()
        return "User not found"

    if user[0] != current_password:
        conn.close()
        return "Current password is incorrect"

    cursor.execute("""
        UPDATE users
        SET password=?
        WHERE id=?
    """, (
        new_password,
        session["user_id"]
    ))

    conn.commit()
    conn.close()

    return redirect("/dashboard")

#FILTER FUNCTION

def build_filter_conditions(user_id):

    from datetime import datetime

    filter_day = request.args.get("day")
    filter_month = request.args.get("month")
    filter_year = request.args.get("year")
    filter_start = request.args.get("start")
    filter_end = request.args.get("end")

    current_year = datetime.now().year
    current_month = datetime.now().month

    expense_conditions = ["user_id=?"]
    expense_params = [user_id]

    income_conditions = ["user_id=?"]
    income_params = [user_id]

    # Custom Range
    if filter_start and filter_end:

        expense_conditions.append("date BETWEEN ? AND ?")
        income_conditions.append("date BETWEEN ? AND ?")

        expense_params.extend([filter_start, filter_end])
        income_params.extend([filter_start, filter_end])

    # Day
    elif filter_day:

        expense_conditions.append("date=?")
        income_conditions.append("date=?")

        expense_params.append(filter_day)
        income_params.append(filter_day)

    # Month
    elif filter_month:

        if not filter_year:
            filter_year = current_year

        expense_conditions.append("strftime('%m',date)=?")
        expense_conditions.append("strftime('%Y',date)=?")

        income_conditions.append("strftime('%m',date)=?")
        income_conditions.append("strftime('%Y',date)=?")

        expense_params.append(f"{int(filter_month):02d}")
        expense_params.append(str(filter_year))

        income_params.append(f"{int(filter_month):02d}")
        income_params.append(str(filter_year))

    # Year
    elif filter_year:

        expense_conditions.append("strftime('%Y',date)=?")
        income_conditions.append("strftime('%Y',date)=?")

        expense_params.append(str(filter_year))
        income_params.append(str(filter_year))

    # Default
    else:

        expense_conditions.append("strftime('%m',date)=?")
        expense_conditions.append("strftime('%Y',date)=?")

        income_conditions.append("strftime('%m',date)=?")
        income_conditions.append("strftime('%Y',date)=?")

        expense_params.append(f"{current_month:02d}")
        expense_params.append(str(current_year))

        income_params.append(f"{current_month:02d}")
        income_params.append(str(current_year))

    expense_where = " AND ".join(expense_conditions)
    income_where = " AND ".join(income_conditions)

    return (
        income_where,
        expense_where,
        income_params,
        expense_params,
        filter_day,
        filter_month,
        filter_year,
        filter_start,
        filter_end
    )

# SHOWING MESSAGE

def get_current_filter_label(
    filter_day,
    filter_month,
    filter_year,
    filter_start,
    filter_end
):

    from calendar import month_name
    from datetime import datetime

    current_year = datetime.now().year
    current_month = datetime.now().month

    if filter_start and filter_end:

        return f"Showing: {filter_start} → {filter_end}"

    elif filter_day:

        return f"Showing: {filter_day}"

    elif filter_month:

        year = filter_year if filter_year else current_year

        return f"Showing: {month_name[int(filter_month)]} {year}"

    elif filter_year:

        return f"Showing: {filter_year}"

    else:

        return f"Showing: {month_name[current_month]} {current_year}"

# FILE NAME
def get_export_filename(
    filter_day,
    filter_month,
    filter_year,
    filter_start,
    filter_end,
    extension
):

    from calendar import month_name
    from datetime import datetime

    current_year = datetime.now().year
    current_month = datetime.now().month

    if filter_start and filter_end:

        return f"PennyTracker_{filter_start}_to_{filter_end}.{extension}"

    elif filter_day:

        return f"PennyTracker_{filter_day}.{extension}"

    elif filter_month:

        year = filter_year if filter_year else current_year

        return f"PennyTracker_{month_name[int(filter_month)]}{year}.{extension}"

    elif filter_year:

        return f"PennyTracker_{filter_year}.{extension}"

    else:

        return f"PennyTracker_{month_name[current_month]}{current_year}.{extension}"
    


# CALCULATE SUMMARY
from helpers.finance_helper import calculate_summary
    

#===============
#CHART ANALYTICS
#===============

def get_chart_data(
    cursor,
    income_where,
    expense_where,
    income_params,
    expense_params,
    filter_day,
    filter_month,
    filter_year
):
#=====================
# PIE CHART DATA
# =====================

    cursor.execute(f"""
    SELECT
    category,
    SUM(amount)
    FROM expense
    WHERE {expense_where}
    GROUP BY category
    ORDER BY SUM(amount) DESC
    """, expense_params)
    pie_data = cursor.fetchall()

    pie_labels = []
    pie_values = []

    for row in pie_data:

        pie_labels.append(row[0])

        pie_values.append(row[1])

# =====================
# GRAPH GROUPING
# =====================

    if filter_year and not filter_month and not filter_day:

        group_by = "strftime('%Y-%m', date)"
        order_by = "strftime('%Y-%m', date)"

    else:
        
        group_by = "date"
        order_by = "date"
# =====================
# INCOME VS EXPENSE TREND
# =====================
    cursor.execute(f"""
    SELECT {group_by},
    SUM(amount) FROM income
    WHERE {income_where}
    GROUP BY {group_by}
    ORDER BY {order_by}
    """, income_params)

    income_data = cursor.fetchall()

    cursor.execute(f"""
    SELECT {group_by},
    SUM(amount)FROM expense
    WHERE {expense_where}
    GROUP BY {group_by}
    ORDER BY {order_by}
    """, expense_params)

    expense_data = cursor.fetchall()


    income_dict = {}
    expense_dict = {}

    for row in income_data:

        income_dict[row[0]] = row[1]

    for row in expense_data:

        expense_dict[row[0]] = row[1]


    all_months = sorted(
    list(
        set(income_dict.keys()) |
        set(expense_dict.keys())
    )
    )


    from datetime import datetime

    trend_labels = []
    income_values = []
    expense_values = []

    for period in all_months:

    # Year Filter → Jan, Feb, Mar...
        if filter_year and not filter_month and not filter_day:
            label = datetime.strptime(period, "%Y-%m").strftime("%b")

    # Default / Month / Custom / Day
        else:
            label = datetime.strptime(period, "%Y-%m-%d").strftime("%d %b")

        trend_labels.append(label)

        income_values.append(
        income_dict.get(period, 0)
    )

        expense_values.append(
        expense_dict.get(period, 0)
    )
    return {
        "pie_labels": pie_labels,
        "pie_values": pie_values,
        "trend_labels": trend_labels,
        "income_values": income_values,
        "expense_values": expense_values
    }

#PIE CHART
from matplotlib.ticker import PercentFormatter

def create_pie_chart(
    pie_labels,
    pie_values
):

    fig, ax = plt.subplots(figsize=(9, 6))

    # Show percentages only if slice >= 5%
    def autopct_format(percent):

        if percent >= 5:
            return f"{percent:.1f}%"

        return ""

    wedges, texts, autotexts = ax.pie(

        pie_values,

        autopct=autopct_format,

        startangle=90,

        pctdistance=0.72,

        colors=[
            "#4F46E5",  # Indigo
            "#10B981",  # Green
            "#F59E0B",  # Amber
            "#EF4444",  # Red
            "#8B5CF6",  # Purple
            "#06B6D4",  # Cyan
            "#EC4899",  # Pink
            "#84CC16"   # Lime
        ],

        wedgeprops={
            "edgecolor": "white",
            "linewidth": 1.5
        }

    )

    # Improve percentage labels
    for text in autotexts:

        text.set_fontsize(10)
        text.set_weight("bold")
        text.set_color("white")

    ax.set_title(
        "Category Breakdown",
        fontsize=15,
        weight="bold",
        pad=15
    )

    ax.legend(

        wedges,

        pie_labels,

        title="Categories",

        loc="center left",

        bbox_to_anchor=(1.02, 0.5),

        fontsize=10,

        title_fontsize=11,

        frameon=False

    )

    ax.axis("equal")

    plt.tight_layout()

    temp_file = tempfile.NamedTemporaryFile(

        delete=False,

        suffix=".png"

    )

    plt.savefig(

        temp_file.name,

        dpi=250,

        bbox_inches="tight"

    )

    plt.close(fig)

    return temp_file.name

# INCOME VS EXPENSE

from matplotlib.ticker import FuncFormatter

def create_trend_chart(
    trend_labels,
    income_values,
    expense_values
):

    fig, ax = plt.subplots(figsize=(11,4.8))

    # =====================
    # INCOME
    # =====================

    ax.plot(
        trend_labels,
        income_values,
        marker="o",
        markersize=8,
        linewidth=3,
        color="#10B981",
        label="Income"
    )

    # =====================
    # EXPENSE
    # =====================

    ax.plot(
        trend_labels,
        expense_values,
        marker="o",
        markersize=8,
        linewidth=3,
        color="#EF4444",
        label="Expense"
    )

    # =====================
    # TITLE
    # =====================

    ax.set_title("")

    # =====================
    # AXIS LABELS
    # =====================

    ax.set_xlabel(
        "Period",
        fontsize=11
    )

    ax.set_ylabel(
        "Amount (₹)",
        fontsize=11
    )

    # =====================
    # Y-AXIS FORMAT
    # =====================

    ax.yaxis.set_major_formatter(
        FuncFormatter(
            lambda x, pos: f"₹{int(x):,}"
        )
    )

    # =====================
    # GRID
    # =====================

    ax.grid(
    linestyle=":",
    linewidth=0.8,
    alpha=0.35
    )

    # =====================
    # LEGEND
    # =====================

    ax.legend(
    loc="upper right",
    frameon=True,
    fontsize=10
    )
    # =====================
    # X LABELS
    # =====================

    plt.xticks(
        rotation=35,
        ha="right"
    )

    plt.tight_layout(pad=2)

    # =====================
    # SAVE IMAGE
    # =====================

    temp_file = tempfile.NamedTemporaryFile(
        delete=False,
        suffix=".png"
    )

    plt.savefig(
        temp_file.name,
        dpi=250,
        bbox_inches="tight"
    )

    plt.close(fig)

    return temp_file.name

#REPORTS

@app.route("/reports")
def reports():

    conn = sqlite3.connect("database/pennytracker.db")

    cursor = conn.cursor()

    user_id = session["user_id"]
    (
    income_where,
    expense_where,
    income_params,
    expense_params,
    filter_day,
    filter_month,
    filter_year,
    filter_start,
    filter_end
    ) = build_filter_conditions(user_id)
    budget_where, budget_params = build_budget_filter_conditions(session["user_id"])

    summary = calculate_summary(
    cursor,
    user_id,
    income_where,
    expense_where,
    income_params,
    expense_params,
    budget_where,
    budget_params
)

    total_income = summary["total_income"]
    total_expense = summary["total_expense"]
    total_budget = summary["total_budget"]

    savings = summary["savings"]
    savings_rate = summary["savings_rate"]

    top_category = summary["top_category"]
    top_category_amount = summary["top_category_amount"]

    spending_style = summary["spending_style"]

    health_score = summary["health_score"]
    health_status = summary["health_status"]
    health_class = summary["health_class"]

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
   
# =====================
# CURRENT FILTER LABEL
# =====================

    current_filter = get_current_filter_label(
    filter_day,
    filter_month,
    filter_year,
    filter_start,
    filter_end
)
    conn.close()


    return render_template(

    "reports.html",

    total_income=total_income,
    total_expense=total_expense,
    total_budget=total_budget,

    savings=savings,
    savings_rate=savings_rate,

    top_category=top_category,
    top_category_amount=top_category_amount,

    spending_style=spending_style,

    health_score=health_score,
    health_status=health_status,
    pie_labels=chart_data["pie_labels"],
    pie_values=chart_data["pie_values"],
    trend_labels=chart_data["trend_labels"],
    income_values=chart_data["income_values"],
    expense_values=chart_data["expense_values"],
    health_class=health_class,
    current_filter=current_filter
    )

#DOWNLOAD EXCEL
from io import BytesIO
from flask import send_file
from openpyxl.styles import Font
from openpyxl.utils import get_column_letter
from openpyxl.styles import PatternFill, Alignment, Border, Side

# =====================
# SET COLUMN WIDTHS
# =====================

def set_column_widths(sheet, widths):

    for column, width in widths.items():

        sheet.column_dimensions[
        get_column_letter(column)
        ].width = width

# =====================
# PREPARE WORKSHEET
# =====================
def prepare_worksheet(sheet):

    print(sheet.title, sheet.dimensions)

    sheet.freeze_panes = "A2"

# STYLE TABLE HEADER
# =====================

def style_table_header(sheet, cells):

    header_fill = PatternFill(
    fill_type="solid",
    start_color="2563EB",
    end_color="2563EB"
    )

    thin_border = Border(
        left=Side(style="thin"),
        right=Side(style="thin"),
        top=Side(style="thin"),
        bottom=Side(style="thin")
    )

    for cell in cells:

        sheet[cell].font = Font(bold=True,color="FFFFFF",size=11)

        sheet[cell].fill = header_fill

        sheet[cell].alignment = Alignment(horizontal="center",vertical="center")

        sheet[cell].border = thin_border
        
    header_row = sheet[cells[0]].row

    sheet.row_dimensions[header_row].height = 22
# =====================
# FORMAT CURRENCY COLUMN
# =====================

def format_currency_column(sheet, column, start_row=2):

    for row in range(start_row, sheet.max_row + 1):

        sheet.cell(row=row, column=column).number_format = '₹#,##0.00'

# =====================
# APPLY TABLE BORDERS
# =====================

def apply_table_borders(sheet, start_row=2):

    thin_border = Border(
        left=Side(style="thin"),
        right=Side(style="thin"),
        top=Side(style="thin"),
        bottom=Side(style="thin")
    )

    for row in sheet.iter_rows(
        min_row=start_row,
        max_row=sheet.max_row,
        max_col=sheet.max_column
    ):

        for cell in row:

            cell.border = thin_border
    # =====================
# SET COLUMN ALIGNMENT
# =====================

from openpyxl.styles import Alignment

def set_column_alignment(
    sheet,
    center_columns=None,
    left_columns=None,
    right_columns=None,
    start_row=2
):

    center_columns = center_columns or []
    left_columns = left_columns or []
    right_columns = right_columns or []

    for row in range(start_row, sheet.max_row + 1):

        for column in center_columns:

            sheet.cell(
                row=row,
                column=column
            ).alignment = Alignment(horizontal="center")

        for column in left_columns:

            sheet.cell(
                row=row,
                column=column
            ).alignment = Alignment(horizontal="left")

        for column in right_columns:

            sheet.cell(
                row=row,
                column=column
            ).alignment = Alignment(horizontal="right")
# =====================
# WRAP TEXT
# =====================

def wrap_text_column(sheet, column, start_row=2):

    for row in range(start_row, sheet.max_row + 1):

        cell = sheet.cell(row=row, column=column)

        cell.alignment = Alignment(
            horizontal=cell.alignment.horizontal,
            vertical="top",
            wrap_text=True
        )


#====================
#DOWNLOAD EXCEL
#====================


@app.route("/download/excel")
def download_excel():

    conn = sqlite3.connect("database/pennytracker.db")
    cursor = conn.cursor()

    user_id = session["user_id"]

    (
        income_where,
        expense_where,
        income_params,
        expense_params,
        filter_day,
        filter_month,
        filter_year,
        filter_start,
        filter_end
    ) = build_filter_conditions(user_id)

    budget_where, budget_params = build_budget_filter_conditions(user_id)

    summary = calculate_summary(
        cursor,
        user_id,
        income_where,
        expense_where,
        income_params,
        expense_params,
         budget_where, 
         budget_params

    )

    current_filter = get_current_filter_label(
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
        "xlsx"
    )
    
# =====================
# INCOME RECORDS
# =====================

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

    income_records = cursor.fetchall()
    # =====================
# EXPENSE RECORDS
# =====================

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
    # =====================
# CATEGORY SUMMARY
# =====================

    cursor.execute(f"""
    SELECT
    category,
    SUM(amount)
    FROM expense
    WHERE {expense_where}
    GROUP BY category
    ORDER BY SUM(amount) DESC
    """, expense_params)

    category_summary = cursor.fetchall()

    wb = Workbook()
    wb.properties.creator = "Penny Tracker"

    wb.properties.title = "Financial Report"

    wb.properties.subject = "Personal Finance Report"

    wb.properties.description = (
    "Generated by Penny Tracker"
    )

    ws = wb.active
    ws.title = "Summary"

    ws.merge_cells("A1:B1")

    ws["A1"] = "Penny Tracker Financial Report"

    ws["A2"] = current_filter

    ws["A3"] = (
    "Generated : "
    + datetime.now().strftime("%d %b %Y  %I:%M %p")
    )

    ws["A1"].alignment = Alignment(
    horizontal="center",
    vertical="center"
)

    ws["A4"] = "Metric"
    ws["B4"] = "Value"

    ws["A1"].font = Font(
    bold=True,
    size=18
)

    ws["A2"].font = Font(
    italic=True,
    size=11
)

    ws["A3"].font = Font(
    italic=True,
    size=10
)
    style_table_header(ws, ["A4", "B4"])

    ws["A5"] = "Total Income"
    ws["B5"] = summary["total_income"]

    ws["A6"] = "Total Expense"
    ws["B6"] = summary["total_expense"]

    ws["A7"] = "Total Budget"
    ws["B7"] = summary["total_budget"]

    ws["A8"] = "Savings"
    ws["B8"] = summary["savings"]

    ws["A9"] = "Savings %"
    ws["B9"] = f'{summary["savings_rate"]}%'

    ws["A10"] = "Health Score"
    ws["B10"] = f'{summary["health_score"]}/100'

    ws["A11"] = "Health Status"
    ws["B11"] = summary["health_status"]

    ws["A12"] = "Top Category"
    ws["B12"] = summary["top_category"]

    ws["A13"] = "Spending Style"
    ws["B13"] = summary["spending_style"]

    set_column_widths(
    ws,
    {
        1: 25,
        2: 20
    }
    )
    ws.freeze_panes = "A4"
    format_currency_column(ws, 2, 5)
    apply_table_borders(ws, 4)
    set_column_alignment(
    ws,
    left_columns=[1],
    right_columns=[2],
    start_row=5
)
# =====================
# INCOME SHEET
# =====================

    income_ws = wb.create_sheet("Income")

    income_ws["A1"] = "Date"
    income_ws["B1"] = "Source"
    income_ws["C1"] = "Description"
    income_ws["D1"] = "Amount"
    
    style_table_header(
    income_ws,
    ["A1", "B1", "C1", "D1"]
    )
    row = 2

    for income in income_records:
        income_ws.cell(row=row, column=1).value = income[0]
        income_ws.cell(row=row, column=2).value = income[1]
        income_ws.cell(row=row, column=3).value = income[2]
        income_ws.cell(row=row, column=4).value = income[3]

        row += 1
    set_column_widths(
    income_ws,
    {
        1: 15,   # Date
        2: 20,   # Source
        3: 40,   # Description
        4: 15    # Amount
    }
    )

    prepare_worksheet(income_ws)
    format_currency_column(income_ws, 4)
    apply_table_borders(income_ws)
    set_column_alignment(
    income_ws,
    center_columns=[1],
    left_columns=[2,3],
    right_columns=[4]
)
    wrap_text_column(income_ws, 3)
# =====================
# EXPENSE SHEET
# =====================

    expense_ws = wb.create_sheet("Expenses")

    expense_ws["A1"] = "Date"
    expense_ws["B1"] = "Category"
    expense_ws["C1"] = "Description"
    expense_ws["D1"] = "Amount"

    style_table_header(
    expense_ws,
    ["A1", "B1", "C1", "D1"]
    )

    row = 2

    for expense in expense_records:
        expense_ws.cell(row=row, column=1).value = expense[0]
        expense_ws.cell(row=row, column=2).value = expense[1]
        expense_ws.cell(row=row, column=3).value = expense[2]
        expense_ws.cell(row=row, column=4).value = expense[3]

        row += 1
    set_column_widths(
    expense_ws,
    {
        1: 15,
        2: 20,
        3: 40,
        4: 15
    }
    )
    prepare_worksheet(expense_ws)
    format_currency_column(expense_ws, 4)
    apply_table_borders(expense_ws)
    set_column_alignment(
    expense_ws,
    center_columns=[1],
    left_columns=[2,3],
    right_columns=[4]
)
    wrap_text_column(expense_ws, 3)
# =====================
# CATEGORY SUMMARY SHEET
# =====================

    category_ws = wb.create_sheet("Category Summary")

    category_ws["A1"] = "Category"
    category_ws["B1"] = "Total Expense"

    style_table_header(
    category_ws,
    ["A1", "B1"]
)

    row = 2

    for category in category_summary:
        category_ws.cell(row=row, column=1).value = category[0]
        category_ws.cell(row=row, column=2).value = category[1]
        row += 1

    set_column_widths(
    category_ws,
    {
        1: 20,
        2: 18
    }
    )
    prepare_worksheet(category_ws)
    format_currency_column(category_ws, 2)
    apply_table_borders(category_ws)
    set_column_alignment(
    category_ws,
    left_columns=[1],
    right_columns=[2]
)
        

    output = BytesIO()

    wb.save(output)

    output.seek(0)

    conn.close()

    return send_file(
        output,
        as_attachment=True,
        download_name=filename,
        mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )

#Automatic page number

from reportlab.lib.units import mm

def add_page_number(canvas, doc):

    canvas.saveState()

    # Footer line
    canvas.setStrokeColor(colors.lightgrey)

    canvas.line(
        20 * mm,
        15 * mm,
        190 * mm,
        15 * mm
    )

    # Footer text
    canvas.setFont("Helvetica", 9)

    canvas.setFillColor(colors.grey)

    canvas.drawString(
        20 * mm,
        10 * mm,
        "Generated by Penny Tracker"
    )

    canvas.drawRightString(
        190 * mm,
        10 * mm,
        f"Page {doc.page}"
    )

    canvas.restoreState()


# =========================
# DOWNLOAD PDF
# =========================


@app.route("/download/pdf")
def download_pdf():

    conn = sqlite3.connect("database/pennytracker.db")

    cursor = conn.cursor()

    user_id = session["user_id"]

    (
        income_where,
        expense_where,
        income_params,
        expense_params,
        filter_day,
        filter_month,
        filter_year,
        filter_start,
        filter_end
    ) = build_filter_conditions(user_id)
    budget_where, budget_params = build_budget_filter_conditions(user_id)

    summary = calculate_summary(
        cursor,
        user_id,
        income_where,
        expense_where,
        income_params,
        expense_params,
        budget_where, 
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

    current_filter = get_current_filter_label(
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
    # =====================
# INCOME RECORDS
# =====================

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

    income_records = cursor.fetchall()

    # =====================
# EXPENSE RECORDS
# =====================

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

    # =====================
# CATEGORY SUMMARY
# =====================

    cursor.execute(f"""
    SELECT
    category,
    SUM(amount)
    FROM expense
    WHERE {expense_where}
    GROUP BY category
    ORDER BY SUM(amount) DESC
    """, expense_params)

    category_summary = cursor.fetchall()

    # =====================
# PDF DOCUMENT
# =====================

    output = BytesIO()

    doc = SimpleDocTemplate(

        output,

        pagesize=A4,

        rightMargin=30,

        leftMargin=30,

        topMargin=30,

        bottomMargin=30

    )

    styles = getSampleStyleSheet()

    story = []
    # =====================
# TITLE
# =====================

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
    summary_table = Table(

    summary_data,

    colWidths=[3.2 * inch, 2.2 * inch]

)
    summary_table.setStyle(

    TableStyle([

        ("BACKGROUND", (0,0), (-1,0), colors.HexColor("#2563EB")),

        ("TEXTCOLOR", (0,0), (-1,0), colors.white),

        ("FONTNAME", (0,0), (-1,0), "Helvetica-Bold"),

        ("GRID", (0,0), (-1,-1), 1, colors.grey),

        ("BOTTOMPADDING", (0,0), (-1,0), 8),

        ("BACKGROUND", (0,1), (-1,-1), colors.whitesmoke),

        ("ALIGN", (1,1), (1,-1), "RIGHT")

    ])

)
    
    story.append(summary_table)

    story.append(Spacer(1, 0.35 * inch))

    

# =====================
# INCOME TABLE
# =====================

    story.append(
    Paragraph(
        "<b>Income Records</b>",
        styles["Heading2"]
    )
)

    income_data = [["Date", "Source", "Description", "Amount"]]

    for record in income_records:

        income_data.append([
        record[0],
        record[1],
       Paragraph(
       record[2] if record[2] else "-",
       styles["BodyText"]
     ),
        f"₹{record[3]:,.2f}"
    ])

    income_table = Table(
    income_data,
    colWidths=[1.2*inch, 1.5*inch, 3*inch, 1.2*inch]
)

    income_table.setStyle(TableStyle([

    ("BACKGROUND",(0,0),(-1,0),colors.HexColor("#2563EB")),
    ("TEXTCOLOR",(0,0),(-1,0),colors.white),
    ("GRID",(0,0),(-1,-1),1,colors.grey),
    ("FONTNAME",(0,0),(-1,0),"Helvetica-Bold"),
    ("BACKGROUND",(0,1),(-1,-1),colors.beige),
    ("ALIGN",(3,1),(3,-1),"RIGHT")

]))

    story.append(income_table)
    story.append(Spacer(1,0.30*inch))
    # =====================
# EXPENSE TABLE
# =====================

    story.append(
    Paragraph(
        "<b>Expense Records</b>",
        styles["Heading2"]
    )
)

    expense_data = [["Date","Category","Description","Amount"]]

    for record in expense_records:

        expense_data.append([
        record[0],
        record[1],
        Paragraph(
        record[2] if record[2] else "-",
        styles["BodyText"]
        ),
        f"₹{record[3]:,.2f}"
    ])

    expense_table = Table(
    expense_data,
    colWidths=[1.2*inch,1.5*inch,3*inch,1.2*inch]
)

    expense_table.setStyle(TableStyle([

    ("BACKGROUND",(0,0),(-1,0),colors.HexColor("#2563EB")),
    ("TEXTCOLOR",(0,0),(-1,0),colors.white),
    ("GRID",(0,0),(-1,-1),1,colors.grey),
    ("FONTNAME",(0,0),(-1,0),"Helvetica-Bold"),
    ("BACKGROUND",(0,1),(-1,-1),colors.beige),
    ("ALIGN",(3,1),(3,-1),"RIGHT")

]))

    story.append(expense_table)
    story.append(Spacer(1,0.30*inch))
    # =====================
# TREND CHART
# =====================

    story.append(
    Paragraph(
        "<b>Income vs Expense Trend</b>",
        styles["Heading2"]
    )
    )

    img = Image(trend_chart_path)
    img.drawWidth = 6.3 * inch
    img.drawHeight = 3.6 * inch

    story.append(img)

# =====================
# CATEGORY SUMMARY
# =====================
    story.append(
    Paragraph(
        "<b>Category Breakdown</b>",
        styles["Heading2"]
    )
    )

    category_data = [["Category","Total"]]

    for record in category_summary:

        category_data.append([
        record[0],
        f"₹{record[1]:,.2f}"
    ])

    category_table = Table(
    category_data,
    colWidths=[3.5*inch,2.0*inch]
)

    category_table.setStyle(TableStyle([

    ("BACKGROUND",(0,0),(-1,0),colors.HexColor("#2563EB")),
    ("TEXTCOLOR",(0,0),(-1,0),colors.white),
    ("GRID",(0,0),(-1,-1),1,colors.grey),
    ("FONTNAME",(0,0),(-1,0),"Helvetica-Bold"),
    ("BACKGROUND",(0,1),(-1,-1),colors.beige),
    ("ALIGN",(1,1),(1,-1),"RIGHT")

]))

    story.append(category_table)

    story.append(Spacer(1, 0.20 * inch))

    story.append(Spacer(1, 0.15 * inch))
    pie_chart_path = create_pie_chart(
    chart_data["pie_labels"],
    chart_data["pie_values"]
    )

    img = Image(pie_chart_path)

    img.drawWidth = 5.8 * inch
    img.drawHeight = 4.2 * inch

    story.append(img)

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

#Logout
@app.route("/logout")
def logout(): 
    session.clear() 
    return redirect(url_for("home"))

if __name__ == "__main__":

    if os.environ.get("WERKZEUG_RUN_MAIN") == "true":

        start_scheduler(app)

    app.run(debug=True)