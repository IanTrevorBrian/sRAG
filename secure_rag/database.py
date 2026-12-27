# Implement the database - creates the basic database structure.

import sqlite3

DB_PATH = "data/rag.db"


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def initialize_database():
    conn = get_connection()

    conn.executescript("""
        CREATE TABLE IF NOT EXISTS users (
            id TEXT PRIMARY KEY,
            organization_id TEXT NOT NULL,
            role TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS documents (
            id TEXT PRIMARY KEY,
            organization_id TEXT NOT NULL,
            title TEXT NOT NULL,
            owner_id TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS chunks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            document_id TEXT NOT NULL,
            content TEXT NOT NULL,
            FOREIGN KEY(document_id)
                REFERENCES documents(id)
        );

        CREATE TABLE IF NOT EXISTS document_permissions (
            document_id TEXT NOT NULL,
            user_id TEXT,
            role TEXT,
            PRIMARY KEY(document_id, user_id, role),
            FOREIGN KEY(document_id)
                REFERENCES documents(id)
        );
    """)

    conn.commit()
    conn.close()