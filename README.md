# Relational Database & Record Management System (Python & PostgreSQL)

A command-line record management application built with **Python** and **PostgreSQL** to store, update, search, import/export CSV data, and generate department-level summary reports using relational database constraints.

> 📄 **Project Overview:** For a quick one-page visual summary of the architecture, database schema, and workflow, see [`relational_db_project_summary.pdf`](./relational_db_project_summary.pdf).

## Key Features
- **Relational Schema Design:** Two linked PostgreSQL tables (`departments` and `employee_records`) using `PRIMARY KEY`, `FOREIGN KEY` (`ON DELETE SET NULL`), `UNIQUE`, and `CHECK` constraints.
- **Full CRUD & Search:** Add departments and employee records, view joined records via `LEFT JOIN`, search records case-insensitively (`ILIKE`), update salary and status, and delete records.
- **Automated Reporting:** Department-wise headcount, active employee count, total payroll, and average salary using `LEFT JOIN`, `GROUP BY`, and conditional `FILTER` aggregations.
- **CSV Bulk Import & Export:** Bulk-insert records from `sample_records.csv` (`ON CONFLICT DO NOTHING`) and export summary reports to `department_summary.csv`.
- **Safe Queries & Environment Security:** Uses parameterized queries (`%s` placeholders via `psycopg2`), context managers, `.env` for credentials, and `.gitignore` to exclude secrets and cache files.

## Tech Stack
- **Python 3.x** (`psycopg2-binary`, `python-dotenv`)
- **PostgreSQL** (pgAdmin 4)
- **VS Code**, **Git**, **GitHub**

## Project Structure
```text
relational_db_record_system/
├── .env
├── .gitignore
├── db.py
├── service.py
├── main.py
├── sample_records.csv
├── department_summary.csv
├── relational_db_project_summary.pdf
└── README.md