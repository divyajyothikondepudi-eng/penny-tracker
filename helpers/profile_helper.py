from flask import (
    session,
    redirect,
    url_for,
    has_request_context
)

from database.db import get_db_connection

import os

from werkzeug.utils import secure_filename

# INITIALS

def get_initials(name):

    return "".join(
        word[0].upper()
        for word in name.split()
    )[:2]


# INJECTER 

def inject_user_context():

    if not has_request_context():
        return {}

    if "user_id" not in session:
        return {}

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT

            name,
            email,
            profile_image,
            created_at,
            daily_budget_email,
            evening_budget_email,
            monthly_report_email

        FROM users

        WHERE id=%s
        """,

        (session["user_id"],)
    )

    user = cursor.fetchone()

    conn.close()

    if not user:
        return {}

    colors = [

        "#4F46E5",
        "#10B981",
        "#F59E0B",
        "#EF4444",
        "#8B5CF6",
        "#06B6D4"

    ]

    avatar_color = colors[
        session["user_id"] % len(colors)
    ]

    return {

        "user_name": user["name"],

        "user_email": user["email"],

        "user_profile_image": user["profile_image"],

        "user_created_at": user["created_at"],

        "user_initials": get_initials(
            user["name"]
        ),

        "avatar_color": avatar_color,

        "daily_budget_email": user["daily_budget_email"],

        "evening_budget_email": user["evening_budget_email"],

        "monthly_report_email": user["monthly_report_email"]

    }


# UPDATE PROFILE

def update_profile_name(request):

    name = request.form["name"].strip()

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        UPDATE users

        SET name=%s

        WHERE id=%s
        """,

        (
            name,
            session["user_id"]
        )
    )

    conn.commit()
    conn.close()

    # Update session immediately
    session["user_name"] = name

    return redirect(url_for("dashboard", profile=1))


# UPLOAD PROFILE

def upload_profile_image_record(request):

    image = request.files["profile_image"]

    if image.filename == "":
        return redirect(url_for("profile"))

    extension = image.filename.rsplit(".", 1)[1].lower()

    filename = f"user_{session['user_id']}.{extension}"

    image_path = os.path.join(
        "static",
        "uploads",
        "profile_images",
        filename
    )

    image.save(image_path)

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        UPDATE users

        SET profile_image=%s

        WHERE id=%s
        """,

        (
            image_path,
            session["user_id"]
        )
    )

    conn.commit()
    conn.close()

    return redirect(url_for("dashboard", profile=1))


# REMOVE PROFILE IMAGE


def remove_profile_image_record():

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT profile_image

        FROM users

        WHERE id=%s
        """,

        (session["user_id"],)
    )

    user = cursor.fetchone()

    if user and user["profile_image"]:

        if os.path.exists(user["profile_image"]):
            os.remove(user["profile_image"])

    cursor.execute(
        """
        UPDATE users

        SET profile_image=NULL

        WHERE id=%s
        """,

        (session["user_id"],)
    )

    conn.commit()
    conn.close()
    return redirect(url_for("dashboard", profile=1))


# PROFILE PAGE

def get_profile_data(user_id):

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT

            name,
            email,
            profile_image,
            created_at

        FROM users

        WHERE id=%s
        """,

        (user_id,)
    )

    user = cursor.fetchone()

    conn.close()

    return {

        "name": user["name"],

        "email": user["email"],

        "profile_image": user["profile_image"],

        "created_at": user["created_at"],

        "initials": get_initials(
            user["name"]
        )

    }