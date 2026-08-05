import csv
import os
import sys
from datetime import datetime

try:
    from tabulate import tabulate
except ImportError:
    print("'tabulate' library is required. Install it using: pip install tabulate")
    sys.exit(1)

from database import Database
import utils


class EmployeeManager:
    """Main class that runs the Employee Management System."""

    def __init__(self):
        self.db = Database()
        self.headers = [
            "ID", "Name", "Age", "Department",
            "Salary (₹)", "Email", "Date of Joining"
        ]
        self.menu_actions = {
            '1': self.add_employee,
            '2': self.view_all_employees,
            '3': self.update_employee,
            '4': self.delete_employee,
            '5': self.search_employee,
            '6': self.department_summary,
            '7': self.salary_statistics,
            '8': self.export_to_csv,
            '9': self.import_from_csv
        }

    def show_menu(self):
        """Displays the main menu."""
        print("\n" + "=" * 60)
        print("               EMPLOYEE MANAGEMENT SYSTEM PRO")
        print("=" * 60)
        print()
        print("[1] Add Employee")
        print("[2] View All Employees")
        print("[3] Update Employee")
        print("[4] Delete Employee")
        print("[5] Search Employee")
        print("[6] Department-wise Summary")
        print("[7] Salary Statistics")
        print("[8] Export Data to CSV")
        print("[9] Import Data from CSV")
        print("[0] Exit")
        print()
        print("=" * 60)

    def run(self):
        """Main loop of the application."""
        while True:
            self.show_menu()
            choice = input("Enter your choice [0-9]: ").strip()

            if choice == '0':
                print("\nThank you for using Employee Management System. Goodbye!")
                break
            
            action = self.menu_actions.get(choice)
            if action:
                action()
            else:
                print("\nInvalid choice. Please enter a number between 0 and 9.")

    # ---- CRUD Operations ----

    def add_employee(self):
        """Takes input from user and adds a new employee."""
        print("\n--- Add New Employee ---")
        name = utils.get_valid_string("Enter Name: ")
        age = utils.get_valid_integer("Enter Age (18-60): ", min_val=18, max_val=60)
        department = utils.get_valid_string("Enter Department: ")
        salary = utils.get_valid_float("Enter Salary (₹): ", min_val=0)
        email = utils.get_valid_email("Enter Email: ")
        doj = datetime.now().strftime("%Y-%m-%d")

        if self.db.add_employee(name, age, department, salary, email, doj):
            print(f"\nEmployee '{name}' added successfully!")
        else:
            print("\nFailed to add employee.")

    def view_all_employees(self):
        """Displays all employee records in a table."""
        print("\n--- All Employees ---")
        employees = self.db.get_all_employees()

        if not employees:
            print("No employees found.")
            return

        print(tabulate(employees, headers=self.headers, tablefmt="grid"))
        print(f"\nTotal: {len(employees)} employee(s)")

    def update_employee(self):
        """Updates an existing employee's details."""
        print("\n--- Update Employee ---")
        emp_id = utils.get_valid_integer("Enter Employee ID to update: ")
        employee = self.db.get_employee_by_id(emp_id)

        if not employee:
            print(f"No employee found with ID {emp_id}.")
            return

        # Show current details
        print("\nCurrent Details:")
        print(tabulate([employee], headers=self.headers, tablefmt="grid"))
        print("\n(Press Enter to keep current value)")

        # Take new values, keep old if user presses Enter
        name = input(f"Name [{employee[1]}]: ").strip() or employee[1]

        age_input = input(f"Age [{employee[2]}]: ").strip()
        age = int(age_input) if age_input.isdigit() else employee[2]

        department = input(f"Department [{employee[3]}]: ").strip() or employee[3]

        salary_input = input(f"Salary [{employee[4]}]: ").strip()
        try:
            salary = float(salary_input) if salary_input else employee[4]
        except ValueError:
            print("Invalid salary input. Keeping old value.")
            salary = employee[4]

        email = input(f"Email [{employee[5]}]: ").strip() or employee[5]
        doj = employee[6]

        if self.db.update_employee(emp_id, name, age, department, salary, email, doj):
            print("\nEmployee updated successfully!")
        else:
            print("\nFailed to update employee.")

    def delete_employee(self):
        """Deletes an employee after confirmation."""
        print("\n--- Delete Employee ---")
        emp_id = utils.get_valid_integer("Enter Employee ID to delete: ")
        employee = self.db.get_employee_by_id(emp_id)

        if not employee:
            print(f"No employee found with ID {emp_id}.")
            return

        print("\nEmployee to delete:")
        print(tabulate([employee], headers=self.headers, tablefmt="grid"))

        if utils.confirm_action("\nAre you sure? (y/n): "):
            if self.db.delete_employee(emp_id):
                print("Employee deleted successfully.")
            else:
                print("Failed to delete employee.")
        else:
            print("Deletion cancelled.")

    # ---- Search & Reports ----

    def search_employee(self):
        """Searches for employees by name or email."""
        print("\n--- Search Employee ---")
        keyword = utils.get_valid_string("Enter name or email to search: ")
        results = self.db.search_employees(keyword)

        if not results:
            print("No matching employees found.")
        else:
            print(f"\nFound {len(results)} result(s):")
            print(tabulate(results, headers=self.headers, tablefmt="grid"))

    def department_summary(self):
        """Shows employee count per department."""
        print("\n--- Department-wise Summary ---")
        summary = self.db.get_department_summary()

        if not summary:
            print("No data available.")
        else:
            print(tabulate(
                summary,
                headers=["Department", "Employee Count"],
                tablefmt="fancy_grid"
            ))

    def salary_statistics(self):
        """Shows salary stats: total, highest, lowest, average."""
        print("\n--- Salary Statistics ---")
        stats = self.db.get_salary_stats()

        if not stats or stats[0] is None:
            print("No salary data available.")
            return

        total, highest, lowest, average = stats
        data = [
            ["Total Salary Payout", f"₹ {total:,.2f}"],
            ["Highest Salary", f"₹ {highest:,.2f}"],
            ["Lowest Salary", f"₹ {lowest:,.2f}"],
            ["Average Salary", f"₹ {average:,.2f}"],
        ]
        print(tabulate(data, headers=["Metric", "Amount"], tablefmt="fancy_grid"))

    # ---- CSV Import / Export ----

    def export_to_csv(self):
        """Exports all employee data to a CSV file."""
        print("\n--- Export to CSV ---")
        filename = utils.get_valid_string("Enter filename (e.g., employees.csv): ")
        if not filename.endswith('.csv'):
            filename += '.csv'

        employees = self.db.get_all_employees()
        if not employees:
            print("No data to export.")
            return

        try:
            with open(filename, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow(self.headers)
                writer.writerows(employees)
            print(f"Data exported successfully to '{filename}'.")
        except IOError as e:
            print(f"Error writing file: {e}")

    def import_from_csv(self):
        """Imports employee data from a CSV file."""
        print("\n--- Import from CSV ---")
        filename = utils.get_valid_string("Enter CSV filename to import: ")

        if not os.path.exists(filename):
            print(f"Error: File '{filename}' not found.")
            return

        try:
            with open(filename, 'r', encoding='utf-8') as f:
                reader = csv.reader(f)
                header = next(reader, None)

                if header is None:
                    print("CSV file is empty.")
                    return

                valid_rows = []
                skipped = 0

                for row in reader:
                    if len(row) < 7:
                        skipped += 1
                        continue

                    try:
                        name = row[1]
                        age = int(row[2])
                        department = row[3]
                        salary = float(row[4])
                        email = row[5]
                        doj = row[6]
                        valid_rows.append((name, age, department, salary, email, doj))
                    except (ValueError, IndexError):
                        skipped += 1

                if not valid_rows:
                    print("No valid data found in the file.")
                    return

                if self.db.insert_many(valid_rows):
                    print(f"Successfully imported {len(valid_rows)} employee(s).")
                else:
                    print("Import failed. Some emails may already exist.")

                if skipped > 0:
                    print(f"({skipped} row(s) were skipped due to invalid data)")

        except IOError as e:
            print(f"Error reading file: {e}")


if __name__ == "__main__":
    app = EmployeeManager()
    app.run()
