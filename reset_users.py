import sqlite3

def reset_users():
    print("Resetting users.db...")
    try:
        db = sqlite3.connect("users.db")
        cursor = db.cursor()
        cursor.execute("DELETE FROM users")
        
        # Add the admin user
        cursor.execute(
            "INSERT INTO users (id, password, role, voted, name, email, phone, voter_id) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            (
                "admin@votesure.com",
                "admin123",
                "admin",
                0,
                "System Admin",
                "admin@votesure.com",
                "0000000000",
                "ADMIN000",
            ),
        )
        db.commit()
        print("deleted all existing users and inserted admin: admin@votesure.com / admin123")
        
        # We can also drop the eligible_voters table since it is no longer used
        cursor.execute("DROP TABLE IF EXISTS eligible_voters")
        db.commit()
        print("Dropped eligible_voters table.")
        
    except Exception as e:
        print(f"Error resetting database: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    reset_users()
