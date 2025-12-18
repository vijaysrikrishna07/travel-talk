import sqlite3

DB_NAME = "traveltalk.db"

def fix_db():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    
    # Tables
    tables = ['users', 'questions', 'answers']
    for t in tables:
        c.execute(f"SELECT * FROM {t} LIMIT 1")
        cols = [description[0] for description in c.description]
        print(f"{t} columns: {cols}")
        
        # Add missing columns safely
        if t == 'users':
            if 'reputation' not in cols:
                print("Adding reputation to users...")
                c.execute("ALTER TABLE users ADD COLUMN reputation INTEGER DEFAULT 0")
            if 'badges' not in cols:
                c.execute("ALTER TABLE users ADD COLUMN badges TEXT")
            if 'is_shadowbanned' not in cols:
                c.execute("ALTER TABLE users ADD COLUMN is_shadowbanned BOOLEAN DEFAULT 0")
                
        if t == 'questions':
            if 'tags' not in cols:
                c.execute("ALTER TABLE questions ADD COLUMN tags TEXT")
            if 'city_slug' not in cols:
                c.execute("ALTER TABLE questions ADD COLUMN city_slug TEXT DEFAULT 'goa'")

        if t == 'answers':
            if 'is_reported' not in cols:
                c.execute("ALTER TABLE answers ADD COLUMN is_reported BOOLEAN DEFAULT 0")
                
    conn.commit()
    print("Database schema verified/repaired.")
    conn.close()

if __name__ == "__main__":
    fix_db()
