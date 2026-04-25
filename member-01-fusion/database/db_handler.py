import sqlite3
import json
from models.schemas import FusionResult

DB_PATH = "database/fusion_results.db"


def init_db():
    """Create the database table if it doesn't exist."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS fusion_results (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT NOT NULL,
            threat_status TEXT NOT NULL,
            severity_level TEXT NOT NULL,
            joint_confidence REAL NOT NULL,
            fence_label TEXT NOT NULL,
            acoustic_label TEXT NOT NULL,
            sensor_id TEXT NOT NULL,
            message TEXT NOT NULL
        )
    ''')
    conn.commit()
    conn.close()
    print("✅ Database initialized.")


def save_result(result: FusionResult):
    """Save a fusion result to the database."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO fusion_results 
        (timestamp, threat_status, severity_level, joint_confidence,
         fence_label, acoustic_label, sensor_id, message)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    ''', (
        result.timestamp,
        result.threat_status,
        result.severity_level,
        result.joint_confidence,
        result.fence_label,
        result.acoustic_label,
        result.sensor_id,
        result.message
    ))
    conn.commit()
    conn.close()


def get_all_results():
    """Retrieve all fusion results from the database."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM fusion_results ORDER BY timestamp DESC')
    rows = cursor.fetchall()
    conn.close()

    results = []
    for row in rows:
        results.append({
            "id": row[0],
            "timestamp": row[1],
            "threat_status": row[2],
            "severity_level": row[3],
            "joint_confidence": row[4],
            "fence_label": row[5],
            "acoustic_label": row[6],
            "sensor_id": row[7],
            "message": row[8]
        })
    return results


def get_recent_threats():
    """Retrieve only REAL_THREAT results."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('''
        SELECT * FROM fusion_results 
        WHERE threat_status = "REAL_THREAT" 
        ORDER BY timestamp DESC LIMIT 10
    ''')
    rows = cursor.fetchall()
    conn.close()

    results = []
    for row in rows:
        results.append({
            "id": row[0],
            "timestamp": row[1],
            "threat_status": row[2],
            "severity_level": row[3],
            "joint_confidence": row[4],
            "fence_label": row[5],
            "acoustic_label": row[6],
            "sensor_id": row[7],
            "message": row[8]
        })
    return results