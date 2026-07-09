from database.db import get_db_connection

try:
    conn = get_db_connection()
    print("✅ PostgreSQL Connected Successfully!")

    conn.close()

except Exception as e:
    print(e)