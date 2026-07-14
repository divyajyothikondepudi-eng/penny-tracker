from flask import (
    session,
    redirect,
    url_for,
    request
)

from database.db import get_db_connection

from helpers.common_helper import get_member_since

from helpers.filter_helper import (
    build_income_filter_conditions,
    get_income_filter_label
)



# ADD INCOME

def add_income_record(request):

    amount = request.form["amount"]
    source = request.form["source"]
    date = request.form["date"]
    description = request.form.get("description", "")

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        INSERT INTO income(

            user_id,
            amount,
            source,
            description,
            date

        )

        VALUES(%s,%s,%s,%s,%s)
        """,

        (

            session["user_id"],
            amount,
            source,
            description,
            date

        )
    )

    conn.commit()
    conn.close()

    return redirect(url_for("income"))


# EDIT INCOME

def edit_income_record(request):

    income_id = request.form["id"]
    amount = request.form["amount"]
    source = request.form["source"]
    date = request.form["date"]
    description = request.form.get("description", "")

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        UPDATE income

        SET

            amount=%s,
            source=%s,
            date=%s,
            description=%s

        WHERE

            id=%s
            AND user_id=%s
        """,

        (

            amount,
            source,
            date,
            description,
            income_id,
            session["user_id"]

        )
    )

    conn.commit()
    conn.close()

    return redirect(url_for("income"))

# DELETE INCOME

def delete_income_record(income_id):

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        DELETE FROM income

        WHERE
            id=%s
            AND user_id=%s
        """,

        (
            income_id,
            session["user_id"]
        )
    )

    conn.commit()
    conn.close()

    return redirect(url_for("income"))



def get_income_page(user_id):

    conn = get_db_connection()
    cursor = conn.cursor()

    # FILTERS
    (
    income_where,
    income_params,
    filter_day,
    filter_month,
    filter_year,
    filter_start,
    filter_end,
    filter_source

   ) = build_income_filter_conditions(user_id)

    current_filter = get_income_filter_label(

    filter_day,
    filter_month,
    filter_year,
    filter_start,
    filter_end,
    filter_source

    )

    
    # TOTAL INCOME
  

    cursor.execute(
        f"""
        SELECT
            COALESCE(SUM(amount),0) AS total_income

        FROM income

        WHERE {income_where}
        """,
        income_params
    )

    total_income = cursor.fetchone()["total_income"]

    
    # INCOME RECORDS
    

    cursor.execute(
        f"""
        SELECT

            id,
            amount,
            source,
            date,
            description

        FROM income

        WHERE {income_where}

        ORDER BY date DESC, id DESC
        """,
        income_params
    )

    income_records = cursor.fetchall()
    

   
    # MEMBER SINCE
    
    member_since = get_member_since(
        cursor,
        user_id
    )

    conn.close()

    return {

        "total_income": total_income,

        "income_records": income_records,

        "current_filter": current_filter,

        "member_since": member_since

    }