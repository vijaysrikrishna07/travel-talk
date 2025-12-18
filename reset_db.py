import sqlite3
import sys

DB_NAME = "traveltalk.db"

def reset_db():
    conn = sqlite3.connect(DB_NAME)
    try:
        # Clear content tables
        print("Clearing questions...")
        conn.execute("DELETE FROM questions")
        print("Clearing answers...")
        conn.execute("DELETE FROM answers")
        print("Clearing interactions (upvotes, reports)...")
        conn.execute("DELETE FROM answer_upvotes")
        conn.execute("DELETE FROM question_upvotes")
        conn.execute("DELETE FROM reports")
        
        # Reset counters
        print("Resetting auto-increment counters...")
        conn.execute("DELETE FROM sqlite_sequence WHERE name IN ('questions', 'answers', 'answer_upvotes', 'question_upvotes', 'reports')")
        
        conn.commit()
        print("Database content reset successfully.")
        
        # Verification
        q_count = conn.execute("SELECT COUNT(*) FROM questions").fetchone()[0]
        a_count = conn.execute("SELECT COUNT(*) FROM answers").fetchone()[0]
        print(f"Remaining Questions: {q_count}")
        print(f"Remaining Answers: {a_count}")
        
    except Exception as e:
        print(f"An error occurred: {e}")
        conn.rollback()
    finally:
        conn.close()

if __name__ == "__main__":
    print("WARNING: This will DELETE ALL QUESTIONS AND ANSWERS. Users will be preserved.")
    
    # Check for -y flag to skip prompt
    if "-y" in sys.argv:
        reset_db()
    else:
        confirm = input("Are you sure you want to proceed? (y/n): ")
        if confirm.lower() == 'y':
            reset_db()
        else:
            print("Operation cancelled.")
