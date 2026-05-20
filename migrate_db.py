import sqlite3

def migrate():
    db = sqlite3.connect("users.db")
    cursor = db.cursor()
    try:
        cursor.execute("PRAGMA table_info('users')")
        cols = [r[1] for r in cursor.fetchall()]
        if 'voter_id' in cols:
            print("Renaming voter_id to aadhar_number in users table...")
            cursor.execute("ALTER TABLE users RENAME COLUMN voter_id TO aadhar_number")
        
        print("Dropping old eligible_voters table...")
        cursor.execute("DROP TABLE IF EXISTS eligible_voters")
        
        print("Clearing out old user and vote data to avoid format mismatch...")
        cursor.execute("DELETE FROM users")
        cursor.execute("DELETE FROM votes")
        
        db.commit()
        print("Migration complete.")
    except Exception as e:
        print(f"Error during migration: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    migrate()
