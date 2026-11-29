import os
import psycopg2
from dotenv import load_dotenv

# Load environment variables from the .env file into the process environment
load_dotenv()


def get_connection():
    """Create and return a new connection to the PostgreSQL database."""
    return psycopg2.connect(
        host=os.getenv("DB_HOST"),
        port=os.getenv("DB_PORT"),
        dbname=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
    )


def initialize_tables():
    """Create required relational tables if they do not already exist."""
    create_departments_sql = """
    CREATE TABLE IF NOT EXISTS departments (
        dept_id SERIAL PRIMARY KEY,
        dept_name VARCHAR(100) UNIQUE NOT NULL,
        location VARCHAR(100) NOT NULL
    );
    """

    create_records_sql = """
    CREATE TABLE IF NOT EXISTS employee_records (
        record_id SERIAL PRIMARY KEY,
        full_name VARCHAR(120) NOT NULL,
        email VARCHAR(150) UNIQUE NOT NULL,
        dept_id INT REFERENCES departments(dept_id) ON DELETE SET NULL,
        salary NUMERIC(12, 2) CHECK (salary > 0),
        status VARCHAR(20) DEFAULT 'Active',
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """

    # Use context managers to ensure connections and cursors are properly closed
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(create_departments_sql)
            cur.execute(create_records_sql)
        conn.commit()