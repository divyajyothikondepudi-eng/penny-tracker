from flask import Flask, render_template, request, session, redirect, url_for
import sqlite3

app = Flask(__name__)

app.secret_key = "pennytracker_secret_key"

# Home Page
@app.route("/")
def home():
    return render_template("index.html")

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

    cursor.execute("""
        INSERT INTO users(
            name,
            email,
            password,
            created_at
        )
        VALUES(?,?,?,?)
    """,(name,email,password,created_at))

    conn.commit()
    conn.close()

    return "Registration Successful"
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

    # =========================
    # TOTAL INCOME
    # =========================

    cursor.execute("""
        SELECT COALESCE(SUM(amount),0)
        FROM income
        WHERE user_id=?
    """, (session["user_id"],))

    total_income = cursor.fetchone()[0]

    # =========================
    # TOTAL EXPENSE
    # =========================

    cursor.execute("""
        SELECT COALESCE(SUM(amount),0)
        FROM expense
        WHERE user_id=?
    """, (session["user_id"],))

    total_expense = cursor.fetchone()[0]

    # =========================
    # BALANCE
    # =========================

    balance = total_income - total_expense

    # =========================
    # BUDGET SUMMARY
    # =========================

    cursor.execute("""
        SELECT category, budget_amount
        FROM budget
        WHERE user_id=?
    """, (session["user_id"],))

    budgets = cursor.fetchall()

    budget_left = 0

    safe_count = 0
    warning_count = 0
    exceeded_count = 0

    for budget in budgets:

        category = budget[0]
        budget_amount = budget[1]

        cursor.execute("""
            SELECT COALESCE(SUM(amount),0)
            FROM expense
            WHERE user_id=?
            AND category=?
        """, (session["user_id"], category))

        spent = cursor.fetchone()[0]

        remaining = budget_amount - spent

        budget_left += max(0, remaining)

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
    """, (session["user_id"],))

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
    """, (session["user_id"],))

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
        username=session["user_name"],
        balance=balance,
        total_income=total_income,
        total_expense=total_expense,
        budget_left=budget_left,
        safe_count=safe_count,
        warning_count=warning_count,
        exceeded_count=exceeded_count,
        recent_records=recent_records
    )
# =========================
# INCOME PAGE
# =========================
@app.route("/income")
def income():

    if "user_id" not in session:
        return redirect(url_for("home"))

    conn = sqlite3.connect("database/pennytracker.db")
    cursor = conn.cursor()

    # Total Income
    cursor.execute("""
        SELECT COALESCE(SUM(amount),0)
        FROM income
        WHERE user_id=?
    """, (session["user_id"],))

    total_income = cursor.fetchone()[0]

    # Income Records (latest first)
    cursor.execute("""
        SELECT id, amount, source, date, description
        FROM income
        WHERE user_id=?
        ORDER BY date DESC
    """, (session["user_id"],))

    income_records = cursor.fetchall()

    conn.close()

    return render_template(
        "income.html",
        total_income=total_income,
        income_records=income_records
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
# =========================
# EXPENSE PAGE
# =========================
@app.route("/expense")
def expense():

    if "user_id" not in session:
        return redirect(url_for("home"))

    conn = sqlite3.connect("database/pennytracker.db")
    cursor = conn.cursor()

    # Total Expense
    cursor.execute("""
        SELECT COALESCE(SUM(amount),0)
        FROM expense
        WHERE user_id=?
    """, (session["user_id"],))

    total_expense = cursor.fetchone()[0]

    # Expense Records
    cursor.execute("""
        SELECT id, amount, category, date, description
        FROM expense
        WHERE user_id=?
        ORDER BY date DESC
    """, (session["user_id"],))

    expense_records = cursor.fetchall()

    conn.close()

    return render_template(
        "expense.html",
        total_expense=total_expense,
        expense_records=expense_records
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
# =========================
# BUDGET PAGE
# =========================
@app.route("/budget")
def budget():

    if "user_id" not in session:
        return redirect(url_for("home"))

    conn = sqlite3.connect("database/pennytracker.db")
    cursor = conn.cursor()

    # Get all budgets
    cursor.execute("""
        SELECT id, category, budget_amount
        FROM budget
        WHERE user_id=?
    """, (session["user_id"],))

    budget_rows = cursor.fetchall()

    budget_records = []

    for row in budget_rows:

        budget_id = row[0]
        category = row[1]
        budget_amount = row[2]

        # Total spent in this category
        cursor.execute("""
            SELECT COALESCE(SUM(amount),0)
            FROM expense
            WHERE user_id=?
            AND category=?
        """, (session["user_id"], category))

        spent = cursor.fetchone()[0]

        remaining = budget_amount - spent

        usage = 0

        if budget_amount > 0:
            usage = round((spent / budget_amount) * 100)

        budget_records.append({
    "id": budget_id,
    "category": category,
    "budget": budget_amount,
    "spent": spent,
    "remaining": remaining,
    "usage": usage,
    "progress_width": min(usage, 100)
    })

    conn.close()

    return render_template(
        "budget.html",
        budget_records=budget_records
    )
# =========================
# ADD BUDGET
# =========================
@app.route("/add_budget", methods=["POST"])
def add_budget():

    if "user_id" not in session:
        return redirect(url_for("home"))

    category = request.form["category"]
    budget_amount = request.form["budget_amount"]

    conn = sqlite3.connect("database/pennytracker.db")
    cursor = conn.cursor()

    # Check whether this category already exists

    cursor.execute("""
        SELECT id
        FROM budget
        WHERE user_id=?
        AND category=?
    """,
    (
        session["user_id"],
        category
    ))

    existing_budget = cursor.fetchone()

    # If category exists -> UPDATE

    if existing_budget:

        cursor.execute("""
            UPDATE budget
            SET budget_amount=?
            WHERE user_id=?
            AND category=?
        """,
        (
            budget_amount,
            session["user_id"],
            category
        ))

    # If category doesn't exist -> INSERT

    else:

        cursor.execute("""
            INSERT INTO budget(
                user_id,
                category,
                budget_amount
            )
            VALUES(?,?,?)
        """,
        (
            session["user_id"],
            category,
            budget_amount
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

    if "user_id" not in session:

        return {}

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

    if user:

        for word in user[0].split():

            initials += word[0].upper()

        initials = initials[:2]

        member_since = datetime.strptime(
        user[3],
        "%Y-%m-%d"
        ).strftime("%b %Y")

        colors = [
      "#4F46E5",  # Indigo
      "#10B981",  # Green
      "#F59E0B",  # Orange
      "#EF4444",  # Red
      "#8B5CF6",  # Purple
      "#06B6D4"   # Cyan
        ]

        avatar_color = colors[session["user_id"] % len(colors)]

        return {
        "user_name": user[0],
        "user_email": user[1],
        "user_profile_image": user[2],
        "user_created_at": user[3],
        "user_initials": initials,
        "avatar_color": avatar_color
        }

    return {}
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
#REPORTS
@app.route("/reports")
def reports():
    conn = sqlite3.connect("database/pennytracker.db")

    cursor = conn.cursor()

    user_id = session["user_id"]


# =====================
# TOTAL INCOME
# =====================

    cursor.execute("""
    SELECT COALESCE(SUM(amount),0)
    FROM income
    WHERE user_id=?
    """, (user_id,))

    total_income = cursor.fetchone()[0]


# =====================
# TOTAL EXPENSE
# =====================

    cursor.execute("""
    SELECT COALESCE(SUM(amount),0)
    FROM expense
    WHERE user_id=?
    """, (user_id,))

    total_expense = cursor.fetchone()[0]


# =====================
# TOTAL BUDGET
# =====================

    cursor.execute("""
    SELECT COALESCE(SUM(budget_amount),0)
    FROM budget
    WHERE user_id=?
    """, (user_id,))

    total_budget = cursor.fetchone()[0]


# =====================
# SAVINGS
# =====================

    savings = total_income - total_expense


# =====================
# SAVINGS RATE
# =====================

    if total_income > 0:

        savings_rate = round(
        (savings / total_income) * 100,
        1
        )

    else:

        savings_rate = 0


# =====================
# TOP SPENDING CATEGORY
# =====================

    cursor.execute("""
     SELECT
    category,
    SUM(amount)
    FROM expense
    WHERE user_id=?
    GROUP BY category
    ORDER BY SUM(amount) DESC
    LIMIT 1
    """, (user_id,))

    top_category_data = cursor.fetchone()

    if top_category_data:

        top_category = top_category_data[0]

        top_category_amount = top_category_data[1]

    else:

        top_category = "None"

        top_category_amount = 0


# =====================
# SPENDING STYLE
# =====================

    if top_category == "Food":

        spending_style = "🍔 Food Lover"

    elif top_category == "Travel":

        spending_style = "✈️ Travel Enthusiast"

    elif top_category == "Shopping":

        spending_style = "🛍️ Shopaholic"

    elif top_category == "Health":

        spending_style = "💪 Wellness Focused"

    elif top_category == "Bills":

        spending_style = "🏠 Responsible Planner"

    else:

         spending_style = "📊 Balanced Spender"


# =====================
# FINANCIAL HEALTH SCORE
# =====================
 
    health_score = 0


# Savings Score (0-50)

    if savings_rate >= 50:

        health_score += 50

    elif savings_rate >= 30:

        health_score += 40

    elif savings_rate >= 10:

        health_score += 25

    else:

        health_score += 10


# Budget Score (0-50)

    if total_budget > 0:

        usage_percent = (
        total_expense / total_budget
    ) * 100

        if usage_percent <= 80:

            health_score += 50

        elif usage_percent <= 100:

            health_score += 35

        elif usage_percent <= 120:

            health_score += 20

        else:

            health_score += 10

    else:

        health_score += 25


# =====================
# HEALTH STATUS
# =====================

    if health_score >= 80:

        health_status = "Excellent"
        health_class="excellent"

    elif health_score >= 60:

        health_status = "Good"
        health_class="good"

    elif health_score >= 40:

        health_status = "Fair"
        health_class="fair"

    else:

        health_status = "Needs Attention"
        health_class="poor"
    # =====================
# PIE CHART DATA
# =====================

    cursor.execute("""
    SELECT
    category,
    SUM(amount)
    FROM expense
    WHERE user_id=?
    GROUP BY category
    ORDER BY SUM(amount) DESC
    """, (user_id,))

    pie_data = cursor.fetchall()

    pie_labels = []
    pie_values = []

    for row in pie_data:

        pie_labels.append(row[0])

        pie_values.append(row[1])

    # =====================
# INCOME VS EXPENSE TREND
# =====================

    cursor.execute("""
    SELECT
    strftime('%Y-%m', date),
    SUM(amount)
    FROM income
    WHERE user_id=?
    GROUP BY strftime('%Y-%m', date)
    ORDER BY strftime('%Y-%m', date)
    """, (user_id,))

    income_data = cursor.fetchall()


    cursor.execute("""
    SELECT
    strftime('%Y-%m', date),
    SUM(amount)
    FROM expense
    WHERE user_id=?
    GROUP BY strftime('%Y-%m', date)
    ORDER BY strftime('%Y-%m', date)
    """, (user_id,))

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


    trend_labels = []
    income_values = []
    expense_values = []

    for month in all_months:

        trend_labels.append(month)

        income_values.append(
        income_dict.get(month, 0)
        )

        expense_values.append(
        expense_dict.get(month, 0)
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
    pie_labels=pie_labels,
    pie_values=pie_values,
    trend_labels=trend_labels,
    income_values=income_values,
    expense_values=expense_values,
    health_class=health_class
    )

#Logout
@app.route("/logout")
def logout():

    session.clear()

    return redirect(url_for("home"))

if __name__ == "__main__":
    app.run(debug=True)