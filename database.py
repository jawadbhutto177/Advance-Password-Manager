import sqlite3
import os

class Database:
    def __init__(self, db_name="passwords.db"):
        self.db_name = db_name
        self.init_db()

    def get_connection(self):
        return sqlite3.connect(self.db_name)

    def init_db(self):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            # Table for users (username, master password hash, salt)
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT UNIQUE,
                    master_hash BLOB,
                    salt BLOB
                )
            ''')
            # Table for password entries (v2: added owner)
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS entries (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    app_name TEXT,
                    username TEXT,
                    email TEXT,
                    phone TEXT,
                    password TEXT,
                    owner TEXT
                )
            ''')
            
            # Migration: Add owner column if it doesn't exist (primitive migration)
            try:
                cursor.execute("ALTER TABLE entries ADD COLUMN owner TEXT")
            except sqlite3.OperationalError:
                pass # Already exists
                
            conn.commit()

    def register_user(self, username, master_hash, salt):
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("INSERT INTO users (username, master_hash, salt) VALUES (?, ?, ?)", 
                               (username, master_hash, salt))
                conn.commit()
                return True
        except sqlite3.IntegrityError:
            return False

    def get_user_data(self, username):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT master_hash, salt FROM users WHERE username=?", (username,))
            return cursor.fetchone()

    def user_exists(self, username):
        return self.get_user_data(username) is not None

    def has_any_users(self):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) FROM users")
            return cursor.fetchone()[0] > 0

    def add_entry(self, app, user, email, phone, pwd, owner):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("INSERT INTO entries (app_name, username, email, phone, password, owner) VALUES (?, ?, ?, ?, ?, ?)",
                           (app, user, email, phone, pwd, owner))
            conn.commit()

    def get_entries(self, owner):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT id, app_name, username, email, phone, password FROM entries WHERE owner=?", (owner,))
            return cursor.fetchall()

    def update_entry(self, entry_id, app, user, email, phone, pwd, owner):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                UPDATE entries SET app_name=?, username=?, email=?, phone=?, password=?
                WHERE id=? AND owner=?
            ''', (app, user, email, phone, pwd, entry_id, owner))
            conn.commit()

    def delete_entry(self, entry_id, owner):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM entries WHERE id=? AND owner=?", (entry_id, owner))
            conn.commit()

    def search_entries(self, query, owner):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT id, app_name, username, email, phone, password FROM entries 
                WHERE owner=? AND (app_name LIKE ? OR username LIKE ? OR email LIKE ?)
            ''', (owner, f'%{query}%', f'%{query}%', f'%{query}%'))
            return cursor.fetchall()
