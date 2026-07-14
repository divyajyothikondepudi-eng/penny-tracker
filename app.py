from flask import Flask, render_template, request, session, redirect, url_for
from datetime import timedelta

app = Flask(__name__)

app.secret_key = "pennytracker_secret_key"

app.permanent_session_lifetime = timedelta(days=30)


# Home Page
@app.route("/")
def home():

    if "user_id" in session:
        return redirect(url_for("dashboard"))

    return render_template(
        "index.html"
    )

from datetime import datetime


# Register User

from helpers.auth_helper import register_user, login_user


@app.route("/register", methods=["POST"])
def register():
    return register_user(request)


# login 


@app.route("/login", methods=["POST"])
def login():
    return login_user(request)



# DASHBOARD

from helpers.dashboard_helper import get_dashboard_data

@app.route("/dashboard")
def dashboard():

    if "user_id" not in session:
        return redirect(url_for("home"))
    
    return render_template(
        "dashboard.html",
        
        **get_dashboard_data(session["user_id"])
    )



# MEMBER SINCE YEAR

from helpers.common_helper import get_member_since


from helpers.income_helper import (
    get_income_page,
    add_income_record,
    edit_income_record, 
    delete_income_record
)
# INCOME ROUTE


@app.route("/income")
def income():

    if "user_id" not in session:
        return redirect(url_for("home"))

    return render_template(
        "income.html",
        **get_income_page(session["user_id"])
    )


# ADD INCOME

@app.route("/add_income", methods=["POST"])
def add_income():
    return add_income_record(request)



# DELETE INCOME

@app.route("/delete_income/<int:id>")
def delete_income(id):
    return delete_income_record(id)


# EDIT INCOME


@app.route("/edit_income", methods=["POST"])
def edit_income():
    return edit_income_record(request)


#EXPENSE FILTER


from helpers.expense_helper import (
    get_expense_page,
    add_expense_record,
    edit_expense_record,
    delete_expense_record
)


# EXPENSE PAGE

@app.route("/expense")
def expense():

    if "user_id" not in session:
        return redirect(url_for("home"))

    return render_template(
        "expense.html",
        **get_expense_page(session["user_id"])
    )

# ADD EXPENSE

@app.route("/add_expense", methods=["POST"])
def add_expense():
    return add_expense_record(request)


# EDIT EXPENSE

@app.route("/edit_expense", methods=["POST"])
def edit_expense():
    return edit_expense_record(request)


# DELETE EXPENSE

@app.route("/delete_expense/<int:id>")
def delete_expense(id):
    return delete_expense_record(id)


from helpers.filter_helper import build_budget_filter_conditions

from helpers.budget_helper import (get_budget_page,add_budget_record,
edit_budget_record,delete_budget_record)

# BUDGET PAGE

@app.route("/budget")
def budget():

    if "user_id" not in session:
        return redirect(url_for("home"))

    return render_template(

        "budget.html",

        **get_budget_page(session["user_id"])

    )


# ADD BUDGET

@app.route("/add_budget", methods=["POST"])
def add_budget():
    return add_budget_record(request)



# EDIT BUDGET


@app.route("/edit_budget", methods=["POST"])
def edit_budget():
    return edit_budget_record(request)



# DELETE BUDGET

@app.route("/delete_budget/<int:id>")
def delete_budget(id):
    return delete_budget_record(id)



# Profile Page

from helpers.profile_helper import (
    get_profile_data,
    inject_user_context,
    upload_profile_image_record,
    update_profile_name,
    remove_profile_image_record
)

@app.route("/profile")
def profile():

    if "user_id" not in session:
        return redirect(url_for("home"))

    return render_template(

        "profile.html",

        **get_profile_data(
            session["user_id"]
        )

    )

# INJECTER 

@app.context_processor
def inject_user():
    return inject_user_context()


#UPLOAD PHOTO 


@app.route("/upload_profile_image", methods=["POST"])
def upload_profile_image():
    return upload_profile_image_record(request)

#UPDATE PHOTO


@app.route("/update_profile", methods=["POST"])
def update_profile():
    return update_profile_name(request)

#REMOVE PHOTO


@app.route("/remove_profile_image", methods=["POST"])
def remove_profile_image():
    return remove_profile_image_record()


#CHANGE PASSWORD

from helpers.changepassword_helper import change_password_helper

@app.route("/change_password", methods=["POST"])
def change_password():
    return change_password_helper()

   

    


#FILTER FUNCTION


from helpers.filter_helper import (build_reports_filter_conditions,
get_reports_filter_label)


# CALCULATE SUMMARY

from helpers.finance_helper import calculate_summary
    


#REPORTS


from helpers.reports_helper import get_reports_data


@app.route("/reports")
def reports():

    if "user_id" not in session:
        return redirect(url_for("home"))

    reports = get_reports_data(session["user_id"])

    return render_template(

        "reports.html",

        **reports

    )


#DOWNLOAD EXCEL

from helpers.download_helper import download_excel

@app.route("/download/excel")
def excel_download():

    if "user_id" not in session:
        return redirect("/")

    return download_excel(session["user_id"])


# DOWNLOAD PDF

from helpers.download_pdf_helper import download_pdf as download_pdf_helper

@app.route("/download/pdf")
def download_pdf():

    return download_pdf_helper(
        session["user_id"]
    )


#Logout
@app.route("/logout")
def logout(): 
    session.clear() 
    return redirect(url_for("home"))


import os
from helpers.scheduler import start_scheduler


if __name__ == "__main__":

    #if os.environ.get("WERKZEUG_RUN_MAIN") == "true":

        #start_scheduler(app)

    app.run(debug=True)