from db import initialize_tables
from service import (
    add_department,
    add_record,
    delete_record,
    export_department_summary_csv,
    get_all_records,
    get_department_summary,
    import_records_from_csv,
    list_departments,
    search_records_by_name,
    update_record_salary_and_status,
)


def print_menu():
    """Display available CLI options to the user."""
    print("\n=== Relational Database & Record Management System ===")
    print("1. Add Department")
    print("2. List Departments")
    print("3. Add Employee Record")
    print("4. View All Records")
    print("5. Search Records by Name")
    print("6. Update Salary & Status")
    print("7. Delete Record")
    print("8. Department Summary Report")
    print("9. Bulk Import Records from CSV")
    print("10. Export Department Summary to CSV")
    print("0. Exit")


def run_cli():
    """Initialize database schema and run the interactive command-line loop."""
    try:
        initialize_tables()
        print("Connected to PostgreSQL and verified schema.")
    except Exception as exc:
        print(f"Failed to initialize database: {exc}")
        return

    while True:
        print_menu()
        choice = input("Enter your choice: ").strip()

        if choice == "1":
            dept_name = input("Department name: ")
            location = input("Location: ")
            dept = add_department(dept_name, location)
            print("Saved department:", dept if dept else "Already exists or failed.")

        elif choice == "2":
            departments = list_departments()
            for d in departments:
                print(d)

        elif choice == "3":
            try:
                full_name = input("Full name: ")
                email = input("Email: ")
                dept_id = int(input("Department ID: "))
                salary = float(input("Salary: "))
                status = input("Status (Active/Inactive) [Active]: ") or "Active"
                record = add_record(full_name, email, dept_id, salary, status)
                print("Inserted record:", record if record else "Insert failed.")
            except ValueError:
                print(
                    "Invalid input: Department ID must be an integer and salary must be numeric."
                )

        elif choice == "4":
            records = get_all_records()
            for r in records:
                print(r)

        elif choice == "5":
            query = input("Enter name to search: ")
            matches = search_records_by_name(query)
            for m in matches:
                print(m)

        elif choice == "6":
            try:
                record_id = int(input("Record ID to update: "))
                new_salary = float(input("New salary: "))
                new_status = input("New status (Active/Inactive): ")
                updated = update_record_salary_and_status(
                    record_id, new_salary, new_status
                )
                print(
                    "Updated record:",
                    updated if updated else "Update failed or ID not found.",
                )
            except ValueError:
                print(
                    "Invalid input: Record ID must be an integer and salary must be numeric."
                )

        elif choice == "7":
            try:
                record_id = int(input("Record ID to delete: "))
                deleted = delete_record(record_id)
                print(
                    "Deleted record:",
                    deleted if deleted else "Delete failed or ID not found.",
                )
            except ValueError:
                print("Invalid input: Record ID must be an integer.")

        elif choice == "8":
            summary = get_department_summary()
            for s in summary:
                print(s)

        elif choice == "9":
            csv_file = (
                input("Enter CSV filename [sample_records.csv]: ").strip()
                or "sample_records.csv"
            )
            count = import_records_from_csv(csv_file)
            print(f"Successfully imported {count} new record(s) from {csv_file}.")

        elif choice == "10":
            out_file = (
                input("Enter output CSV filename [department_summary.csv]: ").strip()
                or "department_summary.csv"
            )
            saved_path = export_department_summary_csv(out_file)
            if saved_path:
                print(f"Summary report exported successfully to {saved_path}.")

        elif choice == "0":
            print("Exiting application. Goodbye!")
            break

        else:
            print("Invalid choice. Please select a valid option.")


if __name__ == "__main__":
    run_cli()
