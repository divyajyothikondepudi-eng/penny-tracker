import os
import psycopg
from psycopg.rows import dict_row
from dotenv import load_dotenv

load_dotenv()

def get_db_connection():

    database_url = os.getenv("DATABASE_URL")

    if database_url:
        return psycopg.connect(
            conninfo=database_url,
            row_factory=dict_row
        )

    return psycopg.connect(
        host=os.getenv("DB_HOST"),
        dbname=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        port=os.getenv("DB_PORT"),
        row_factory=dict_row
    )