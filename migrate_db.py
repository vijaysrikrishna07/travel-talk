import sqlite3

DB_NAME = "traveltalk.db"

def add_column(conn, table, column_def):
    try:
        conn.execute(f"ALTER TABLE {table} ADD COLUMN {column_def}")
        print(f"Added column {column_def} to {table}")
    except sqlite3.OperationalError:
        print(f"Column {column_def} already exists in {table} (skipping)")

def migrate_db():
    conn = sqlite3.connect(DB_NAME)
    
    # 1. Update Users Table
    add_column(conn, "users", "reputation INTEGER DEFAULT 0")
    add_column(conn, "users", "is_shadowbanned BOOLEAN DEFAULT 0")
    add_column(conn, "users", "badges TEXT") # Stored as JSON string e.g., "['expert', 'verified']"
    add_column(conn, "users", "joined_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP")

    # 2. Update Questions Table
    add_column(conn, "questions", "tags TEXT")
    add_column(conn, "questions", "city_slug TEXT DEFAULT 'goa'")

    # 3. Update Answers Table
    add_column(conn, "answers", "is_reported BOOLEAN DEFAULT 0")
    add_column(conn, "answers", "media_type TEXT DEFAULT 'image'") # 'image', 'video', 'audio'

    # 4. Create New Interaction Tables
    conn.execute('''
        CREATE TABLE IF NOT EXISTS question_upvotes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            question_id INTEGER NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users (id),
            FOREIGN KEY (question_id) REFERENCES questions (id),
            UNIQUE(user_id, question_id)
        )
    ''')

    conn.execute('''
        CREATE TABLE IF NOT EXISTS answer_upvotes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            answer_id INTEGER NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users (id),
            FOREIGN KEY (answer_id) REFERENCES answers (id),
            UNIQUE(user_id, answer_id)
        )
    ''')

    conn.execute('''
        CREATE TABLE IF NOT EXISTS reports (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            reporter_id INTEGER NOT NULL,
            answer_id INTEGER NOT NULL,
            reason TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (reporter_id) REFERENCES users (id),
            FOREIGN KEY (answer_id) REFERENCES answers (id)
        )
    ''')
    
    conn.commit()
    conn.close()
    print("Database migration complete.")

if __name__ == "__main__":
    migrate_db()
