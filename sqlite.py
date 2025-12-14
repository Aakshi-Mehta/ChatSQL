import sqlite3
from pathlib import Path

# Database path
db_path = Path(__file__).parent / "employee.db"

conn = sqlite3.connect(db_path)
cursor = conn.cursor()

# -------------------------
# Tables
# -------------------------
cursor.execute("""
CREATE TABLE IF NOT EXISTS departments (
    department_id INTEGER PRIMARY KEY AUTOINCREMENT,
    department_name TEXT NOT NULL
);
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS employees (
    employee_id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    age INTEGER,
    department_id INTEGER,
    role TEXT,
    salary INTEGER,
    joining_date TEXT,
    FOREIGN KEY (department_id) REFERENCES departments(department_id)
);
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS attendance (
    attendance_id INTEGER PRIMARY KEY AUTOINCREMENT,
    employee_id INTEGER,
    date TEXT,
    status TEXT,
    FOREIGN KEY (employee_id) REFERENCES employees(employee_id)
);
""")

# -------------------------
# Sample Data
# -------------------------
cursor.executemany(
    "INSERT INTO departments (department_name) VALUES (?)",
    [("Engineering",), ("HR",), ("Finance",), ("Design",)]
)

cursor.executemany("""
INSERT INTO employees (name, age, department_id, role, salary, joining_date)
VALUES (?, ?, ?, ?, ?, ?)
""", [
    ("Aarav Sharma", 28, 1, "Software Engineer", 90000, "2022-06-15"),
    ("Neha Verma", 32, 2, "HR Manager", 85000, "2021-03-10"),
    ("Rohan Mehta", 35, 3, "Financial Analyst", 95000, "2020-11-01"),
    ("Priya Singh", 26, 4, "Product Designer", 80000, "2023-01-20"),
])

cursor.executemany("""
INSERT INTO attendance (employee_id, date, status)
VALUES (?, ?, ?)
""", [
    (1, "2024-10-01", "Present"),
    (2, "2024-10-01", "Present"),
    (3, "2024-10-01", "Absent"),
    (4, "2024-10-01", "Present"),
])

conn.commit()
conn.close()

print("✅ employee.db created successfully")
