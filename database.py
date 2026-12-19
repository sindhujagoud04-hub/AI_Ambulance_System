
import sqlite3
from datetime import datetime


def create_database():

    conn = sqlite3.connect("ambulance.db")
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS emergencies (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            emergency_id TEXT UNIQUE,
            patient_name TEXT,
            age INTEGER,
            emergency_type TEXT,
            severity TEXT,
            latitude REAL,
            longitude REAL,
            contact TEXT,
            created_at TEXT
        )
    """)

    conn.commit()
    conn.close()


def save_emergency(patient):

    conn = sqlite3.connect("ambulance.db")
    cursor = conn.cursor()

    cursor.execute("""
        INSERT OR IGNORE INTO emergencies
        (emergency_id, patient_name, age, emergency_type,
         severity, latitude, longitude, contact, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        patient["Emergency ID"],
        patient["Patient Name"],
        patient["Age"],
        patient["Emergency Type"],
        patient["Severity"],
        patient["Latitude"],
        patient["Longitude"],
        patient["Contact"],
        datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    ))

    conn.commit()
    conn.close()


def get_all_emergencies():

    conn = sqlite3.connect("ambulance.db")

    cursor = conn.cursor()

    cursor.execute("SELECT * FROM emergencies ORDER BY id DESC")

    records = cursor.fetchall()

    conn.close()

    return records


if __name__ == "__main__":

    create_database()

    print("SQLite Database Created Successfully!")
