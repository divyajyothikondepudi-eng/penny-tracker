import os
import psycopg
from psycopg.rows import dict_row
from dotenv import load_dotenv

load_dotenv()

def get_db_connection():
    return psycopg.connect(
        conninfo=os.getenv("DATABASE_URL"),
        row_factory=dict_row
    )