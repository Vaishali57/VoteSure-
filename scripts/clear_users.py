import sqlite3
import os

def clear_data():
    db_path = 'users.db'
    if not os.path.exists(db_path):
        print(f"Error: {db_path} not found.")
        return

    try:
        db = sqlite3.connect(db_path)
        cur = db.cursor()
        
        # Delete from users
        cur.execute('DELETE FROM users')
        print(f"Deleted {cur.rowcount} rows from users table.")
        
        # Delete from votes
        cur.execute('DELETE FROM votes')
        print(f"Deleted {cur.rowcount} rows from votes table.")
        
        db.commit()
        db.close()
        print("Database cleared successfully.")
    except Exception as e:
        print(f"An error occurred: {e}")

if __name__ == '__main__':
    clear_data()
