from flask import (
    request,
    session,
    redirect,
    url_for,
    flash
)

from werkzeug.security import (
    check_password_hash,
    generate_password_hash
)

from database.db import get_db_connection

from helpers.auth_helper import is_strong_password


# ==========================
# SUCCESS TOAST
# ==========================

def show_success_toast(message):

    session["toast_message"] = message
    session["toast_type"] = "success"


# ==========================
# CHANGE PASSWORD
# ==========================

def change_password_helper():

    if "user_id" not in session:
        return redirect(url_for("login"))

    current_password = request.form["current_password"].strip()

    new_password = request.form["new_password"].strip()

    confirm_password = request.form["confirm_password"].strip()

    next_url = request.form.get("next_url") or url_for("dashboard")


    # -------------------------
    # Confirm Password
    # -------------------------

    if new_password != confirm_password:

        flash(
            "Passwords do not match.",
            "confirm_error"
        )

        return redirect(next_url)


    # -------------------------
    # Password Strength
    # -------------------------

    if not is_strong_password(new_password):

        flash(
            "Password must contain at least 8 characters, uppercase, lowercase, number and special character.",
            "new_error"
        )

        return redirect(next_url)


    # -------------------------
    # Database
    # -------------------------

    conn = get_db_connection()

    cursor = conn.cursor()

    cursor.execute("""

        SELECT password

        FROM users

        WHERE id=%s

    """, (

        session["user_id"],

    ))

    user = cursor.fetchone()

    if not user:

        cursor.close()

        conn.close()

        flash(
            "User not found.",
            "current_error"
        )

        return redirect(next_url)


    # -------------------------
    # Verify Current Password
    # -------------------------

    if not check_password_hash(

        user["password"],

        current_password

    ):

        cursor.close()

        conn.close()

        flash(
            "Current password is incorrect.",
            "current_error"
        )

        return redirect(next_url)


    # -------------------------
    # Update Password
    # -------------------------

    hashed_password = generate_password_hash(new_password)

    cursor.execute("""

        UPDATE users

        SET password=%s

        WHERE id=%s

    """, (

        hashed_password,

        session["user_id"]

    ))

    conn.commit()

    cursor.close()

    conn.close()


    # -------------------------
    # Success Toast
    # -------------------------
    

    show_success_toast(
    "Password updated successfully!"
)

    return redirect(
    next_url or url_for("dashboard")
)