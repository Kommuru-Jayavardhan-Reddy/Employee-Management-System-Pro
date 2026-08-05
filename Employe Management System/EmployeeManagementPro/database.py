import sqlite3


class Database:
    """Handles all database operations for the Employee Management System."""

    def __init__(self, db_name="employees.db"):
        self.db_name = db_name
        self.create_table()

    def get_connection(self):
        """Returns a new connection to the SQLite database."""
        return sqlite3.connect(self.db_name)

    def create_table(self):
        """Creates the employees table if it doesn't already exist."""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS employees (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    age INTEGER NOT NULL,
                    department TEXT NOT NULL,
                    salary REAL NOT NULL,
                    email TEXT UNIQUE NOT NULL,
                    date_of_joining TEXT NOT NULL
                )
            ''')
            conn.commit()
            conn.close()
        except sqlite3.Error as e:
            print("Error creating table:", e)

    def add_employee(self, name, age, department, salary, email, doj):
        """Inserts a new employee record into the database."""
        query = '''
            INSERT INTO employees (name, age, department, salary, email, date_of_joining)
            VALUES (?, ?, ?, ?, ?, ?)
        '''
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute(query, (name, age, department, salary, email, doj))
            conn.commit()
            conn.close()
            return True
        except sqlite3.IntegrityError:
            print("Error: An employee with this email already exists.")
            return False
        except sqlite3.Error as e:
            print("Database error:", e)
            return False

    def get_all_employees(self):
        """Fetches all employee records from the database."""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM employees")
            rows = cursor.fetchall()
            conn.close()
            return rows
        except sqlite3.Error as e:
            print("Error fetching employees:", e)
            return []

    def get_employee_by_id(self, emp_id):
        """Fetches a single employee record by ID."""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM employees WHERE id = ?", (emp_id,))
            row = cursor.fetchone()
            conn.close()
            return row
        except sqlite3.Error as e:
            print("Error fetching employee:", e)
            return None

    def search_employees(self, keyword):
        """Searches for employees whose name or email matches the keyword."""
        query = "SELECT * FROM employees WHERE name LIKE ? OR email LIKE ?"
        pattern = f"%{keyword}%"
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute(query, (pattern, pattern))
            rows = cursor.fetchall()
            conn.close()
            return rows
        except sqlite3.Error as e:
            print("Search error:", e)
            return []

    def update_employee(self, emp_id, name, age, department, salary, email, doj):
        """Updates an existing employee's details."""
        query = '''
            UPDATE employees
            SET name = ?, age = ?, department = ?, salary = ?, email = ?, date_of_joining = ?
            WHERE id = ?
        '''
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute(query, (name, age, department, salary, email, doj, emp_id))
            conn.commit()
            rows_affected = cursor.rowcount
            conn.close()
            return rows_affected > 0
        except sqlite3.IntegrityError:
            print("Error: This email is already used by another employee.")
            return False
        except sqlite3.Error as e:
            print("Update error:", e)
            return False

    def delete_employee(self, emp_id):
        """Deletes an employee record by ID."""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute("DELETE FROM employees WHERE id = ?", (emp_id,))
            conn.commit()
            rows_affected = cursor.rowcount
            conn.close()
            return rows_affected > 0
        except sqlite3.Error as e:
            print("Delete error:", e)
            return False

    def get_department_summary(self):
        """Returns employee count grouped by department."""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute(
                "SELECT department, COUNT(*) FROM employees GROUP BY department"
            )
            rows = cursor.fetchall()
            conn.close()
            return rows
        except sqlite3.Error as e:
            print("Summary error:", e)
            return []

    def get_salary_stats(self):
        """Returns total, max, min, and average salary."""
        query = "SELECT SUM(salary), MAX(salary), MIN(salary), AVG(salary) FROM employees"
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute(query)
            result = cursor.fetchone()
            conn.close()
            return result
        except sqlite3.Error as e:
            print("Stats error:", e)
            return None

    def insert_many(self, data_list):
        """Inserts multiple employee records at once (used for CSV import)."""
        query = '''
            INSERT INTO employees (name, age, department, salary, email, date_of_joining)
            VALUES (?, ?, ?, ?, ?, ?)
        '''
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.executemany(query, data_list)
            conn.commit()
            conn.close()
            return True
        except sqlite3.Error as e:
            print("Bulk insert error:", e)
            return False
