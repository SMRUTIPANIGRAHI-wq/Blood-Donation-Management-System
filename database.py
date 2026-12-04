"""
database.py
-----------
All SQLite database setup and query logic lives here, kept separate from
app.py so the Flask routes stay easy to read.
"""

import sqlite3
from datetime import datetime

DB_PATH = "blood_donation.db"


def get_connection():
    """Open a connection with row access by column name (like a dict)."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    """Create tables if they don't exist yet. Safe to call every startup."""
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS donors (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            age INTEGER NOT NULL,
            gender TEXT NOT NULL,
            weight REAL NOT NULL,
            blood_group TEXT NOT NULL,
            hemoglobin REAL NOT NULL,
            phone TEXT NOT NULL,
            city TEXT NOT NULL,
            last_donation_date TEXT,
            has_chronic_condition INTEGER NOT NULL DEFAULT 0,
            has_recent_illness INTEGER NOT NULL DEFAULT 0,
            created_at TEXT NOT NULL
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS requests (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            patient_name TEXT NOT NULL,
            hospital TEXT NOT NULL,
            blood_group TEXT NOT NULL,
            units_needed INTEGER NOT NULL,
            city TEXT NOT NULL,
            urgency TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'Open',
            created_at TEXT NOT NULL
        )
    """)

    conn.commit()
    conn.close()


# ---------------------------------------------------------------------
# Donor queries
# ---------------------------------------------------------------------

def add_donor(data: dict):
    conn = get_connection()
    conn.execute("""
        INSERT INTO donors
            (name, age, gender, weight, blood_group, hemoglobin, phone, city,
             last_donation_date, has_chronic_condition, has_recent_illness, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        data["name"], data["age"], data["gender"], data["weight"],
        data["blood_group"], data["hemoglobin"], data["phone"], data["city"],
        data.get("last_donation_date") or None,
        data.get("has_chronic_condition", 0),
        data.get("has_recent_illness", 0),
        datetime.now().isoformat(timespec="seconds"),
    ))
    conn.commit()
    conn.close()


def get_donors(blood_group: str = None, city: str = None):
    conn = get_connection()
    query = "SELECT * FROM donors WHERE 1=1"
    params = []
    if blood_group:
        query += " AND blood_group = ?"
        params.append(blood_group)
    if city:
        query += " AND city LIKE ?"
        params.append(f"%{city}%")
    query += " ORDER BY created_at DESC"
    rows = conn.execute(query, params).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_donor_by_id(donor_id: int):
    conn = get_connection()
    row = conn.execute("SELECT * FROM donors WHERE id = ?", (donor_id,)).fetchone()
    conn.close()
    return dict(row) if row else None


def donor_count():
    conn = get_connection()
    n = conn.execute("SELECT COUNT(*) AS n FROM donors").fetchone()["n"]
    conn.close()
    return n


def blood_group_distribution():
    conn = get_connection()
    rows = conn.execute("""
        SELECT blood_group, COUNT(*) AS n
        FROM donors GROUP BY blood_group ORDER BY n DESC
    """).fetchall()
    conn.close()
    return {r["blood_group"]: r["n"] for r in rows}


# ---------------------------------------------------------------------
# Request queries
# ---------------------------------------------------------------------

def add_request(data: dict):
    conn = get_connection()
    conn.execute("""
        INSERT INTO requests (patient_name, hospital, blood_group, units_needed,
                               city, urgency, status, created_at)
        VALUES (?, ?, ?, ?, ?, ?, 'Open', ?)
    """, (
        data["patient_name"], data["hospital"], data["blood_group"],
        data["units_needed"], data["city"], data["urgency"],
        datetime.now().isoformat(timespec="seconds"),
    ))
    conn.commit()
    conn.close()


def get_requests():
    conn = get_connection()
    rows = conn.execute("SELECT * FROM requests ORDER BY created_at DESC").fetchall()
    conn.close()
    return [dict(r) for r in rows]


def request_count(status=None):
    conn = get_connection()
    if status:
        n = conn.execute("SELECT COUNT(*) AS n FROM requests WHERE status = ?",
                          (status,)).fetchone()["n"]
    else:
        n = conn.execute("SELECT COUNT(*) AS n FROM requests").fetchone()["n"]
    conn.close()
    return n
