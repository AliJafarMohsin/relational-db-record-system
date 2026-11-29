import csv
from pathlib import Path
from psycopg2 import Error as PsycopgError
from db import get_connection


def add_department(dept_name: str, location: str):
    """Insert a new department or ignore if it already exists."""
    sql = """
    INSERT INTO departments (dept_name, location)
    VALUES (%s, %s)
    ON CONFLICT (dept_name) DO NOTHING
    RETURNING dept_id, dept_name, location;
    """
    try:
        with get_connection() as conn:
            with conn.cursor() as cur:
                # Pass values as a tuple so psycopg2 safely parameterizes the query
                cur.execute(sql, (dept_name.strip(), location.strip()))
                row = cur.fetchone()
            conn.commit()
        return row
    except PsycopgError as exc:
        print(f"Database error while adding department: {exc}")
        return None


def list_departments():
    """Fetch all departments ordered by department ID."""
    sql = """
    SELECT dept_id, dept_name, location
    FROM departments
    ORDER BY dept_id;
    """
    try:
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(sql)
                return cur.fetchall()
    except PsycopgError as exc:
        print(f"Database error while fetching departments: {exc}")
        return []


def add_record(
    full_name: str, email: str, dept_id: int, salary: float, status: str = "Active"
):
    """Insert a new employee record into employee_records."""
    sql = """
    INSERT INTO employee_records (full_name, email, dept_id, salary, status)
    VALUES (%s, %s, %s, %s, %s)
    RETURNING record_id, full_name, email, dept_id, salary, status;
    """
    try:
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    sql,
                    (
                        full_name.strip(),
                        email.strip().lower(),
                        dept_id,
                        salary,
                        status.strip(),
                    ),
                )
                created = cur.fetchone()
            conn.commit()
        return created
    except PsycopgError as exc:
        print(f"Database error while inserting record: {exc}")
        return None


def get_all_records():
    """Retrieve all employee records joined with their department details."""
    sql = """
    SELECT
        r.record_id,
        r.full_name,
        r.email,
        COALESCE(d.dept_name, 'Unassigned') AS department_name,
        COALESCE(d.location, 'N/A') AS location,
        r.salary,
        r.status,
        r.created_at
    FROM employee_records r
    LEFT JOIN departments d ON r.dept_id = d.dept_id
    ORDER BY r.record_id;
    """
    try:
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(sql)
                return cur.fetchall()
    except PsycopgError as exc:
        print(f"Database error while retrieving records: {exc}")
        return []


def search_records_by_name(name_query: str):
    """Search employee records using a case-insensitive partial name match."""
    sql = """
    SELECT
        r.record_id,
        r.full_name,
        r.email,
        COALESCE(d.dept_name, 'Unassigned') AS department_name,
        r.salary,
        r.status
    FROM employee_records r
    LEFT JOIN departments d ON r.dept_id = d.dept_id
    WHERE r.full_name ILIKE %s
    ORDER BY r.record_id;
    """
    try:
        with get_connection() as conn:
            with conn.cursor() as cur:
                # Wrap search string with wildcards for partial matching
                cur.execute(sql, (f"%{name_query.strip()}%",))
                return cur.fetchall()
    except PsycopgError as exc:
        print(f"Database error while searching records: {exc}")
        return []


def update_record_salary_and_status(record_id: int, new_salary: float, new_status: str):
    """Update salary and employment status for a specific record ID."""
    sql = """
    UPDATE employee_records
    SET salary = %s, status = %s
    WHERE record_id = %s
    RETURNING record_id, full_name, salary, status;
    """
    try:
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(sql, (new_salary, new_status.strip(), record_id))
                updated = cur.fetchone()
            conn.commit()
        return updated
    except PsycopgError as exc:
        print(f"Database error while updating record: {exc}")
        return None


def delete_record(record_id: int):
    """Delete an employee record by record ID and return the removed row."""
    sql = """
    DELETE FROM employee_records
    WHERE record_id = %s
    RETURNING record_id, full_name;
    """
    try:
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(sql, (record_id,))
                deleted = cur.fetchone()
            conn.commit()
        return deleted
    except PsycopgError as exc:
        print(f"Database error while deleting record: {exc}")
        return None


def get_department_summary():
    """Generate an aggregated summary of headcount and payroll per department."""
    sql = """
    SELECT
        COALESCE(d.dept_name, 'Unassigned') AS department_name,
        COUNT(r.record_id) AS total_records,
        COUNT(r.record_id) FILTER (WHERE r.status = 'Active') AS active_records,
        COALESCE(SUM(r.salary), 0) AS total_salary,
        ROUND(COALESCE(AVG(r.salary), 0), 2) AS avg_salary
    FROM departments d
    LEFT JOIN employee_records r ON d.dept_id = r.dept_id
    GROUP BY d.dept_name
    ORDER BY total_salary DESC;
    """
    try:
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(sql)
                return cur.fetchall()
    except PsycopgError as exc:
        print(f"Database error while generating department summary: {exc}")
        return []


def import_records_from_csv(csv_path: str = "sample_records.csv"):
    """Bulk-insert employee records from a CSV file into employee_records."""
    file_path = Path(csv_path.strip())
    if not file_path.exists():
        print(f"CSV file not found: {file_path}")
        return 0

    sql = """
    INSERT INTO employee_records (full_name, email, dept_id, salary, status)
    VALUES (%s, %s, %s, %s, %s)
    ON CONFLICT (email) DO NOTHING;
    """
    inserted_count = 0

    try:
        with open(file_path, mode="r", newline="", encoding="utf-8") as csv_file:
            reader = csv.DictReader(csv_file)
            with get_connection() as conn:
                with conn.cursor() as cur:
                    for row in reader:
                        # Skip empty rows if present in the CSV
                        if not row.get("full_name") or not row.get("email"):
                            continue
                        status_val = (row.get("status") or "Active").strip()
                        cur.execute(
                            sql,
                            (
                                row["full_name"].strip(),
                                row["email"].strip().lower(),
                                int(row["dept_id"]),
                                float(row["salary"]),
                                status_val,
                            ),
                        )
                        inserted_count += cur.rowcount
                conn.commit()
        return inserted_count
    except (PsycopgError, ValueError, KeyError) as exc:
        print(f"Error importing records from CSV: {exc}")
        return inserted_count


def export_department_summary_csv(output_path: str = "department_summary.csv"):
    """Export the aggregated department summary report to a CSV file."""
    rows = get_department_summary()
    headers = [
        "department_name",
        "total_records",
        "active_records",
        "total_salary",
        "avg_salary",
    ]
    try:
        with open(
            output_path.strip(), mode="w", newline="", encoding="utf-8"
        ) as csv_file:
            writer = csv.writer(csv_file)
            writer.writerow(headers)
            writer.writerows(rows)
        return output_path.strip()
    except OSError as exc:
        print(f"Error exporting summary to CSV: {exc}")
        return None
