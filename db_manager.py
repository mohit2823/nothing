"""
database.py
------------
Handles the SQLite database connection and schema
creation for the Library Management System. This module
is the single point of contact between the rest of the
application and the database file.
"""

import sqlite3
import hashlib
import os
import sys

DB_NAME = "library.db"


class Database:
    """
    Wraps a SQLite connection and creates the schema if
    it does not already exist.
    """

    def __init__(self, db_path=DB_NAME):
        self.db_path = db_path
        self.connection = sqlite3.connect(self.db_path)
        self.connection.row_factory = sqlite3.Row
        self.cursor = self.connection.cursor()
        self.create_tables()
        self.seed_default_admin()

    def create_tables(self):
        """
        Create all required tables if they do not
        already exist.
        """
        self.cursor.executescript("""
        CREATE TABLE IF NOT EXISTS ADMIN (
            admin_id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS BOOKS (
            book_id TEXT PRIMARY KEY,
            title TEXT NOT NULL,
            author TEXT NOT NULL,
            publisher TEXT,
            category TEXT,
            isbn TEXT,
            price REAL DEFAULT 0,
            total_qty INTEGER NOT NULL DEFAULT 1,
            available_qty INTEGER NOT NULL DEFAULT 1
        );

        CREATE TABLE IF NOT EXISTS MEMBERS (
            member_id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            address TEXT,
            phone TEXT,
            email TEXT,
            membership_date TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'Active'
        );

        CREATE TABLE IF NOT EXISTS ISSUE_RECORDS (
            issue_id INTEGER PRIMARY KEY AUTOINCREMENT,
            book_id TEXT NOT NULL,
            member_id TEXT NOT NULL,
            issue_date TEXT NOT NULL,
            due_date TEXT NOT NULL,
            return_date TEXT,
            fine REAL DEFAULT 0,
            FOREIGN KEY (book_id)
                REFERENCES BOOKS (book_id),
            FOREIGN KEY (member_id)
                REFERENCES MEMBERS (member_id)
        );
        """)
        self.connection.commit()

    def seed_default_admin(self):
        """
        Insert a default administrator account on first
        run only.
        """
        self.cursor.execute(
            "SELECT COUNT(*) FROM ADMIN"
        )
        count = self.cursor.fetchone()[0]
        if count == 0:
            default_password = "admin123"
            password_hash = hashlib.sha256(
                default_password.encode()
            ).hexdigest()
            self.cursor.execute(
                "INSERT INTO ADMIN "
                "(username, password_hash) "
                "VALUES (?, ?)",
                ("admin", password_hash),
            )
            self.connection.commit()

    def execute(self, query, params=()):
        """
        Execute a write query (INSERT/UPDATE/DELETE)
        and commit.
        """
        self.cursor.execute(query, params)
        self.connection.commit()
        return self.cursor

    def fetchone(self, query, params=()):
        self.cursor.execute(query, params)
        return self.cursor.fetchone()

    def fetchall(self, query, params=()):
        self.cursor.execute(query, params)
        return self.cursor.fetchall()

    def close(self):
        self.connection.close()


def get_db_path():
    """
    Return the absolute path to the database file.

    When running as a PyInstaller .exe (sys.frozen is
    True), save the database next to the executable so
    that data persists across runs. In normal Python
    mode, save it beside this source file as before.
    """
    if getattr(sys, "frozen", False):
        # PyInstaller sets sys.frozen = True and
        # sys.executable = path to the .exe file.
        base_dir = os.path.dirname(sys.executable)
    else:
        base_dir = os.path.dirname(
            os.path.abspath(__file__)
        )
    return os.path.join(base_dir, DB_NAME)
