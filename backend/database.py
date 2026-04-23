import sqlite3
import json
import os
from datetime import datetime

DB_PATH = "history.db"

def init_db():
    """Initializes the database and creates the history table."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS analysis_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT,
            filename TEXT,
            score INTEGER,
            classification TEXT,
            result_json TEXT,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    conn.commit()
    conn.close()

def save_analysis(title, filename, score, classification, result_dict):
    """Saves an analysis result to the database."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO analysis_history (title, filename, score, classification, result_json)
        VALUES (?, ?, ?, ?, ?)
    ''', (title, filename, score, classification, json.dumps(result_dict)))
    conn.commit()
    conn.close()

def get_history(limit=10):
    """Fetches the most recent analysis results."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('''
        SELECT id, title, filename, score, classification, result_json, timestamp 
        FROM analysis_history 
        ORDER BY timestamp DESC 
        LIMIT ?
    ''', (limit,))
    rows = cursor.fetchall()
    conn.close()
    
    history = []
    for row in rows:
        history.append({
            "id": row[0],
            "title": row[1],
            "filename": row[2],
            "score": row[3],
            "classification": row[4],
            "result": json.loads(row[5]),
            "timestamp": row[6]
        })
    return history

def delete_history_item(item_id):
    """Deletes a specific history item."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('DELETE FROM analysis_history WHERE id = ?', (item_id,))
    conn.commit()
    conn.close()
