import sqlite3

DB_NAME = "traveltalk.db"

def check_schema():
    try:
        conn = sqlite3.connect(DB_NAME)
        conn.row_factory = sqlite3.Row
        cur = conn.cursor()
        
        print("--- Checking Tables ---")
        tables = cur.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()
        table_names = [t[0] for t in tables]
        print("Tables found:", table_names)
        
        expected_tables = ['users', 'questions', 'answers', 'question_upvotes', 'answer_upvotes', 'reports']
        for t in expected_tables:
            if t not in table_names:
                print(f"ERROR: Missing table {t}")
        
        print("\n--- Checking Users Columns ---")
        users_cols = [c[1] for c in cur.execute("PRAGMA table_info(users)").fetchall()]
        print("Users columns:", users_cols)
        if 'reputation' not in users_cols: print("ERROR: Missing 'reputation' in users")
        
        print("\n--- Checking Questions Columns ---")
        q_cols = [c[1] for c in cur.execute("PRAGMA table_info(questions)").fetchall()]
        print("Questions columns:", q_cols)
        if 'tags' not in q_cols: print("ERROR: Missing 'tags' in questions")

        print("\n--- Checking Answers Columns ---")
        a_cols = [c[1] for c in cur.execute("PRAGMA table_info(answers)").fetchall()]
        print("Answers columns:", a_cols)
        if 'is_reported' not in a_cols: print("ERROR: Missing 'is_reported' in answers")
        
        print("\n--- Schema Check Done ---")
        conn.close()
    except Exception as e:
        print(f"CRITICAL ERROR: {e}")

if __name__ == "__main__":
    check_schema()
