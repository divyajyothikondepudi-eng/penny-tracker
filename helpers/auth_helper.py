import re
from datetime import datetime

from flask import (
    render_template,
    redirect,
    url_for,
    session
)

from werkzeug.security import (
    generate_password_hash,
    check_password_hash
)

from database.db import get_db_connection

# PASSWORD STRENGTH CHECKING

def is_strong_password(password):

    if len(password) < 8:
        return False

    if not re.search(r"[A-Z]", password):
        return False

    if not re.search(r"[a-z]", password):
        return False

    if not re.search(r"[0-9]", password):
        return False

    if not re.search(r"[!@#$%^&*(),.?\":{}|<>_\-+=/\\[\]]", password):
        return False

    return True

# EMAIL VALIDATION 

def is_valid_email(email):

    email_pattern = r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$"

    return re.match(email_pattern, email)

# AUTH ERROR

def auth_error(message, popup):

    return render_template(
        "index.html",
        toast_message=message,
        toast_type="error",
        open_popup=popup
    )

# REGISTER FUNCTION

def register_user(request):

    name = request.form["name"]
    email = request.form["email"]
    password = request.form["password"]
    confirm_password = request.form["confirm_password"]

    created_at = datetime.now().strftime("%Y-%m-%d")

    # Email validation

    if not is_valid_email(email):
        return auth_error(
            "Please enter a valid email address.",
            "register"
        )

    # Strong password validation

    if not is_strong_password(password):
        return auth_error(
            "Password must be at least 8 characters and include uppercase, lowercase, number and special character.",
            "register"
        )

    # Confirm password

    if password != confirm_password:
        return auth_error(
            "Passwords do not match.",
            "register"
        )

    conn = get_db_connection()
    cursor = conn.cursor()

    # Check duplicate email
    cursor.execute(
        "SELECT id FROM users WHERE email=%s",
        (email,)
    )

    existing_user = cursor.fetchone()
    

    if existing_user:
        conn.close()
        return auth_error(
            "An account with this email already exists.",
            "register"
        )

    # Hash password
    hashed_password = generate_password_hash(password)

    # Insert new user
    cursor.execute("""
        INSERT INTO users(
            name,
            email,
            password,
            created_at
        )
        VALUES(%s,%s,%s,%s)
        RETURNING id
    """,
    (
        name,
        email,
        hashed_password,
        created_at
    ))

    result = cursor.fetchone()

    if result is None:

        conn.rollback()

        cursor.close()

        conn.close()

        return auth_error(
        "Registration failed.",
        "register"
        )

    user_id = result["id"]

    conn.commit()
    cursor.close()
    conn.close()

    # Login automatically
    
    session.permanent = True
    session["user_id"] = user_id
    session["user_name"] = name

    return redirect(url_for("dashboard"))


# LOGIN FUNCTION

def login_user(request):

    email = request.form["email"].strip().lower()
    password = request.form["password"]

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT id, name, password
        FROM users
        WHERE email=%s
        """,
        (email,)
    )

    user = cursor.fetchone()

    conn.close()

    if user and check_password_hash(user["password"], password):

        session.permanent = True
        session["user_id"] = user["id"]
        session["user_name"] = user["name"]

        return redirect(url_for("dashboard"))

    return auth_error(
        "Invalid email or password.",
        "login"
    )