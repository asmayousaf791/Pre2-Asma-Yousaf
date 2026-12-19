"""
Temporary SQLite Student Database (G:\AI_Agent_Project\student_db.py)
Stores sample university student records (ID, Name, Department, Status, Semester, GPA)
so the AI Agent can query, filter, summarize, add, and update students in real time.
"""

import sqlite3
from pathlib import Path
from typing import Dict, List, Optional


DB_PATH = Path(__file__).resolve().parent / "students_temp.db"

SEED_STUDENTS = [
    ("STU-101", "Asma Yousaf", "Artificial Intelligence", "Active", 7, 3.88, "asma.yousaf@uni.edu"),
    ("STU-102", "Ali Raza", "Computer Science", "Active", 6, 3.45, "ali.raza@uni.edu"),
    ("STU-103", "Ayesha Khan", "Data Science", "Active", 8, 3.92, "ayesha.khan@uni.edu"),
    ("STU-104", "Bilal Ahmed", "Software Engineering", "On-Leave", 5, 3.10, "bilal.ahmed@uni.edu"),
    ("STU-105", "Fatima Noor", "Artificial Intelligence", "Graduated", 8, 3.79, "fatima.noor@uni.edu"),
    ("STU-106", "Usman Tariq", "Computer Science", "Probation", 4, 2.15, "usman.tariq@uni.edu"),
    ("STU-107", "Hira Malik", "Data Science", "Active", 5, 3.65, "hira.malik@uni.edu"),
    ("STU-108", "Hamza Siddiqui", "Electrical Engineering", "Active", 7, 3.30, "hamza.s@uni.edu"),
    ("STU-109", "Zainab Shah", "Software Engineering", "Graduated", 8, 3.84, "zainab.shah@uni.edu"),
    ("STU-110", "Saad Mahmood", "Artificial Intelligence", "Active", 3, 3.55, "saad.m@uni.edu"),
    ("STU-111", "Mariam Butt", "Computer Science", "Active", 6, 3.72, "mariam.butt@uni.edu"),
    ("STU-112", "Danish Iqbal", "Electrical Engineering", "Probation", 2, 2.05, "danish.i@uni.edu"),
    ("STU-113", "Sana Javed", "Data Science", "On-Leave", 6, 3.40, "sana.javed@uni.edu"),
    ("STU-114", "Omar Farooq", "Software Engineering", "Active", 7, 3.60, "omar.farooq@uni.edu"),
    ("STU-115", "Noor Fatima", "Artificial Intelligence", "Active", 5, 3.95, "noor.fatima@uni.edu"),
]


def get_conn() -> sqlite3.Connection:
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    return conn


def init_db(reset: bool = False) -> None:
    """Create temporary SQLite students table and populate with seed data if empty."""
    with get_conn() as conn:
        if reset:
            conn.execute("DROP TABLE IF EXISTS students")
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS students (
                student_id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                department TEXT NOT NULL,
                status TEXT NOT NULL,
                semester INTEGER NOT NULL,
                gpa REAL NOT NULL,
                email TEXT NOT NULL
            )
            """
        )
        count = conn.execute("SELECT COUNT(*) FROM students").fetchone()[0]
        if count == 0:
            conn.executemany(
                "INSERT INTO students (student_id, name, department, status, semester, gpa, email) "
                "VALUES (?, ?, ?, ?, ?, ?, ?)",
                SEED_STUDENTS,
            )
        conn.commit()


def fetch_all_students() -> List[Dict]:
    init_db()
    with get_conn() as conn:
        rows = conn.execute("SELECT * FROM students ORDER BY student_id").fetchall()
        return [dict(r) for r in rows]


def search_students_db(
    name: str = "",
    department: str = "",
    status: str = "",
    min_gpa: float = 0.0,
) -> List[Dict]:
    init_db()
    clauses = ["gpa >= ?"]
    params: List = [float(min_gpa or 0.0)]

    if name.strip():
        clauses.append("LOWER(name) LIKE ?")
        params.append(f"%{name.strip().lower()}%")
    if department.strip():
        dept_q = department.strip().lower()
        # Handle common abbreviations cleanly
        alias = {
            "ai": "artificial intelligence",
            "cs": "computer science",
            "ds": "data science",
            "se": "software engineering",
            "ee": "electrical engineering",
        }
        dept_q = alias.get(dept_q, dept_q)
        clauses.append("LOWER(department) LIKE ?")
        params.append(f"%{dept_q}%")
    if status.strip():
        clauses.append("LOWER(status) LIKE ?")
        params.append(f"%{status.strip().lower()}%")

    sql = f"SELECT * FROM students WHERE {' AND '.join(clauses)} ORDER BY gpa DESC"
    with get_conn() as conn:
        rows = conn.execute(sql, params).fetchall()
        return [dict(r) for r in rows]


def get_db_summary() -> Dict:
    init_db()
    with get_conn() as conn:
        total = conn.execute("SELECT COUNT(*) FROM students").fetchone()[0]
        by_dept = dict(
            conn.execute("SELECT department, COUNT(*) FROM students GROUP BY department").fetchall()
        )
        by_status = dict(
            conn.execute("SELECT status, COUNT(*) FROM students GROUP BY status").fetchall()
        )
        avg_gpa = round(conn.execute("SELECT AVG(gpa) FROM students").fetchone()[0], 2)
        return {
            "total_students": total,
            "average_gpa": avg_gpa,
            "by_department": by_dept,
            "by_status": by_status,
        }


def update_status_db(student_name: str, new_status: str) -> Optional[Dict]:
    init_db()
    with get_conn() as conn:
        row = conn.execute(
            "SELECT * FROM students WHERE LOWER(name) LIKE ? LIMIT 1",
            (f"%{student_name.strip().lower()}%",),
        ).fetchone()
        if not row:
            return None
        conn.execute(
            "UPDATE students SET status = ? WHERE student_id = ?",
            (new_status.strip(), row["student_id"]),
        )
        conn.commit()
        updated = conn.execute(
            "SELECT * FROM students WHERE student_id = ?", (row["student_id"],)
        ).fetchone()
        return dict(updated)


def add_student_db(
    name: str,
    department: str,
    status: str = "Active",
    semester: int = 1,
    gpa: float = 3.5,
) -> Dict:
    init_db()
    with get_conn() as conn:
        count = conn.execute("SELECT COUNT(*) FROM students").fetchone()[0]
        new_id = f"STU-{101 + count}"
        email = name.strip().lower().replace(" ", ".") + "@uni.edu"
        conn.execute(
            "INSERT INTO students (student_id, name, department, status, semester, gpa, email) "
            "VALUES (?, ?, ?, ?, ?, ?, ?)",
            (new_id, name.strip(), department.strip(), status.strip(), int(semester), float(gpa), email),
        )
        conn.commit()
        row = conn.execute("SELECT * FROM students WHERE student_id = ?", (new_id,)).fetchone()
        return dict(row)


if __name__ == "__main__":
    init_db()
    print("Student DB Ready:", get_db_summary())
