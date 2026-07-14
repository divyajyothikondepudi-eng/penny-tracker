from datetime import datetime


def get_member_since(cursor, user_id):

    cursor.execute(
        """
        SELECT
            EXTRACT(YEAR FROM created_at) AS joined_year

        FROM users

        WHERE id=%s
        """,

        (user_id,)
    )

    result = cursor.fetchone()

    if result and result["joined_year"] is not None:

        return int(result["joined_year"])

    return datetime.now().year