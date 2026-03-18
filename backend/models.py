import sqlite3
from datetime import datetime
from typing import Optional, List
import json

DATABASE_PATH = "ai_university.db"

def get_db_connection():
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_database():
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Users table - stores all user types
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            user_type TEXT NOT NULL CHECK(user_type IN ('student', 'teacher', 'admin')),
            full_name TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            warning_count INTEGER DEFAULT 0
        )
    ''')
    
    # Student transcripts table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS transcripts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL,
            file_name TEXT NOT NULL,
            file_path TEXT NOT NULL,
            cgpa REAL,
            semester INTEGER,
            uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (student_id) REFERENCES users(id)
        )
    ''')
    
    # Chat history table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS chat_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            advisor_type TEXT NOT NULL CHECK(advisor_type IN ('batch', 'psychiatrist', 'warning')),
            message TEXT NOT NULL,
            role TEXT NOT NULL CHECK(role IN ('user', 'assistant')),
            timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    ''')
    
    # Admin uploaded documents table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS admin_documents (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            admin_id INTEGER NOT NULL,
            file_name TEXT NOT NULL,
            file_path TEXT NOT NULL,
            document_type TEXT NOT NULL CHECK(document_type IN ('handbook', 'prospectus', 'rules')),
            uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (admin_id) REFERENCES users(id)
        )
    ''')
    
    # Psychiatrist classifications table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS psychiatrist_classifications (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL,
            message TEXT NOT NULL,
            classification TEXT NOT NULL CHECK(classification IN ('minimum', 'mild', 'moderate', 'severe')),
            confidence REAL,
            timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (student_id) REFERENCES users(id)
        )
    ''')
    
    # Internships data table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS internships (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            company TEXT NOT NULL,
            location TEXT,
            description TEXT,
            requirements TEXT,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    conn.commit()
    conn.close()
    print("Database initialized successfully")

class User:
    @staticmethod
    def create(email: str, password: str, user_type: str, full_name: str):
        conn = get_db_connection()
        cursor = conn.cursor()
        try:
            cursor.execute(
                'INSERT INTO users (email, password, user_type, full_name) VALUES (?, ?, ?, ?)',
                (email, password, user_type, full_name)
            )
            conn.commit()
            user_id = cursor.lastrowid
            conn.close()
            return user_id
        except sqlite3.IntegrityError:
            conn.close()
            return None
    
    @staticmethod
    def find_by_email(email: str):
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM users WHERE email = ?', (email,))
        user = cursor.fetchone()
        conn.close()
        return dict(user) if user else None
    
    @staticmethod
    def find_by_id(user_id: int):
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM users WHERE id = ?', (user_id,))
        user = cursor.fetchone()
        conn.close()
        return dict(user) if user else None
    
    @staticmethod
    def update_warning_count(user_id: int, warning_count: int):
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute('UPDATE users SET warning_count = ? WHERE id = ?', (warning_count, user_id))
        conn.commit()
        conn.close()

class Transcript:
    @staticmethod
    def create(student_id: int, file_name: str, file_path: str, cgpa: float = None, semester: int = None):
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(
            'INSERT INTO transcripts (student_id, file_name, file_path, cgpa, semester) VALUES (?, ?, ?, ?, ?)',
            (student_id, file_name, file_path, cgpa, semester)
        )
        conn.commit()
        transcript_id = cursor.lastrowid
        conn.close()
        return transcript_id
    
    @staticmethod
    def get_by_student(student_id: int):
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM transcripts WHERE student_id = ? ORDER BY uploaded_at DESC', (student_id,))
        transcripts = cursor.fetchall()
        conn.close()
        return [dict(t) for t in transcripts]
    
    @staticmethod
    def get_latest(student_id: int):
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM transcripts WHERE student_id = ? ORDER BY uploaded_at DESC LIMIT 1', (student_id,))
        transcript = cursor.fetchone()
        conn.close()
        return dict(transcript) if transcript else None

class ChatHistory:
    @staticmethod
    def add_message(user_id: int, advisor_type: str, message: str, role: str):
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(
            'INSERT INTO chat_history (user_id, advisor_type, message, role) VALUES (?, ?, ?, ?)',
            (user_id, advisor_type, message, role)
        )
        conn.commit()
        conn.close()
    
    @staticmethod
    def get_history(user_id: int, advisor_type: str, limit: int = 50):
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(
            'SELECT * FROM chat_history WHERE user_id = ? AND advisor_type = ? ORDER BY timestamp DESC LIMIT ?',
            (user_id, advisor_type, limit)
        )
        messages = cursor.fetchall()
        conn.close()
        return [dict(m) for m in reversed(messages)]

class AdminDocument:
    @staticmethod
    def create(admin_id: int, file_name: str, file_path: str, document_type: str):
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(
            'INSERT INTO admin_documents (admin_id, file_name, file_path, document_type) VALUES (?, ?, ?, ?)',
            (admin_id, file_name, file_path, document_type)
        )
        conn.commit()
        doc_id = cursor.lastrowid
        conn.close()
        return doc_id
    
    @staticmethod
    def get_all():
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM admin_documents ORDER BY uploaded_at DESC')
        documents = cursor.fetchall()
        conn.close()
        return [dict(d) for d in documents]
    
    @staticmethod
    def delete(doc_id: int):
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT file_path FROM admin_documents WHERE id = ?', (doc_id,))
        doc = cursor.fetchone()
        if doc:
            cursor.execute('DELETE FROM admin_documents WHERE id = ?', (doc_id,))
            conn.commit()
            conn.close()
            return dict(doc)
        conn.close()
        return None

class PsychiatristClassification:
    @staticmethod
    def create(student_id: int, message: str, classification: str, confidence: float):
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(
            'INSERT INTO psychiatrist_classifications (student_id, message, classification, confidence) VALUES (?, ?, ?, ?)',
            (student_id, message, classification, confidence)
        )
        conn.commit()
        conn.close()
    
    @staticmethod
    def get_by_student(student_id: int):
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(
            'SELECT * FROM psychiatrist_classifications WHERE student_id = ? ORDER BY timestamp DESC',
            (student_id,)
        )
        classifications = cursor.fetchall()
        conn.close()
        return [dict(c) for c in classifications]
    
    @staticmethod
    def get_all_stats():
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT classification, COUNT(*) as count 
            FROM psychiatrist_classifications 
            GROUP BY classification
        ''')
        stats = cursor.fetchall()
        conn.close()
        return [dict(s) for s in stats]

class Analytics:
    @staticmethod
    def get_student_performance():
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT u.id, u.full_name, u.email, u.warning_count, t.cgpa, t.semester
            FROM users u
            LEFT JOIN transcripts t ON u.id = t.student_id
            WHERE u.user_type = 'student'
            GROUP BY u.id
        ''')
        students = cursor.fetchall()
        conn.close()
        return [dict(s) for s in students]
    
    @staticmethod
    def get_depression_stats():
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT u.id, u.full_name, u.email, pc.classification, pc.confidence, pc.timestamp
            FROM users u
            INNER JOIN psychiatrist_classifications pc ON u.id = pc.student_id
            WHERE u.user_type = 'student'
            AND pc.id IN (
                SELECT MAX(id) FROM psychiatrist_classifications GROUP BY student_id
            )
            ORDER BY pc.timestamp DESC
        ''')
        stats = cursor.fetchall()
        conn.close()
        return [dict(s) for s in stats]

# Initialize database when module is imported
init_database()
