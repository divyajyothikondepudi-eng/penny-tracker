import sqlite3

# CALCULATE SUMMARY


def calculate_summary(
    cursor,
    user_id,
    income_where,
    expense_where,
    income_params,
    expense_params,
    budget_where,
    budget_params
):

    # =====================
    # TOTAL INCOME
    # =====================

    cursor.execute(f"""
    SELECT COALESCE(SUM(amount),0)
    FROM income
    WHERE {income_where}
    """, income_params)

    total_income = cursor.fetchone()[0]

    # =====================
    # TOTAL EXPENSE
    # =====================

    cursor.execute(f"""
    SELECT COALESCE(SUM(amount),0)
    FROM expense
    WHERE {expense_where}
    """, expense_params)

    total_expense = cursor.fetchone()[0]

    # =====================
    # TOTAL BUDGET
    # =====================

    cursor.execute(f"""
   SELECT COALESCE(SUM(budget_amount),0)
   FROM budget
   WHERE {budget_where}
   """, budget_params)

    total_budget = cursor.fetchone()[0]

    # =====================
    # SAVINGS
    # =====================

    savings = total_income - total_expense
    remaining_budget = total_budget - total_expense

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

    cursor.execute(f"""
    SELECT
    category,
    SUM(amount)
    FROM expense
    WHERE {expense_where}
    GROUP BY category
    ORDER BY SUM(amount) DESC
    LIMIT 1
    """, expense_params)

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

    if total_income == 0 and total_expense == 0:
        health_score = 0
        health_status = "No Data"
        health_class = "nodata"

    else:

        health_score = 0

    # -----------------------------
    # Savings Rate (80 Marks)
    # -----------------------------

        if savings_rate >= 80:

            health_score += 80

        elif savings_rate >= 60:

            health_score += 70

        elif savings_rate >= 40:
            health_score += 60
        
        elif savings_rate >= 20:
            health_score += 45

        elif savings_rate >= 10:
            health_score += 30

        elif savings_rate >= 0:

            health_score += 15

        else:

            health_score += 0

    # -----------------------------
    # Budget Discipline (20 Marks)
    # -----------------------------

    if total_budget > 0:

        usage_percent = (total_expense / total_budget) * 100

        if usage_percent <= 80:

            health_score += 20

        elif usage_percent <= 100:

            health_score += 15

        elif usage_percent <= 120:

            health_score += 8

        else:

            health_score += 0

    else:

        # No budget → neutral
        pass

    # Keep score between 0-100
    health_score = max(0, min(100, round(health_score)))

    # -----------------------------
    # Health Status
    # -----------------------------

    if health_score >= 90:

        health_status = "Excellent"
        health_class = "excellent"

    elif health_score >= 75:

        health_status = "Very Good"
        health_class = "good"

    elif health_score >= 60:

        health_status = "Good"
        health_class = "good"

    elif health_score >= 40:

        health_status = "Fair"
        health_class = "fair"

    else:

        health_status = "Needs Attention"
        health_class = "poor"

    return {
        "total_income": total_income,
        "total_expense": total_expense,
        "total_budget": total_budget,
        "savings": savings,
        "savings_rate": savings_rate,
        "top_category": top_category,
        "top_category_amount": top_category_amount,
        "spending_style": spending_style,
        "health_score": health_score,
        "health_status": health_status,
        "health_class": health_class,
        "remaining_budget": remaining_budget
    }

#USER SUMMARY

def get_user_summary(user_id):

    conn = sqlite3.connect("database/pennytracker.db")

    cursor = conn.cursor()

    income_where = "user_id=?"

    expense_where = "user_id=?"

    income_params = (user_id,)

    expense_params = (user_id,)

    summary = calculate_summary(

        cursor,

        user_id,

        income_where,

        expense_where,

        income_params,

        expense_params

    )

    conn.close()

    return summary

#SMART INSIGHT

def generate_smart_insight(summary):

    if summary["total_income"] == 0:

        return (
            "Start recording your income to receive meaningful financial insights."
        )

    if summary["total_expense"] == 0:

        return (
            "Excellent! No expenses recorded today. Keep tracking consistently."
        )

    if summary["savings"] < 0:

        return (
            "Your expenses are higher than your income. Consider reducing non-essential spending."
        )

    if summary["health_score"] >= 90:

        return (
            "Outstanding! Your finances are in excellent shape. Keep up the great work."
        )

    if summary["health_score"] >= 75:

        return (
            "You're managing your finances well. Stay consistent with your budget."
        )

    if summary["savings_rate"] >= 30:

        return (
            "You're saving more than 30% of your income. That's an excellent saving habit!"
        )

    if summary["remaining_budget"] <= 0:

        return (
            "You've used all of your budget. Avoid unnecessary spending until your next budget cycle."
        )

    if summary["top_category"] == "Food":

        return (
            "Food is your biggest expense. Cooking at home a little more could increase your savings."
        )

    if summary["top_category"] == "Shopping":

        return (
            "Shopping is your largest expense. Reviewing recent purchases may help reduce costs."
        )

    if summary["top_category"] == "Travel":

        return (
            "Travel expenses are leading this period. Planning trips ahead can help you save."
        )

    return (
        "Keep tracking every transaction. Small improvements lead to big financial success."
    )