import sqlite3

try:
    conn = sqlite3.connect('users.db')
    c = conn.cursor()

    # Check for the admin user
    c.execute("SELECT id, password, role FROM users WHERE role='admin'")
    rows = c.fetchall()
    print("Admin users found:", rows)
    
except Exception as e:
    print("Error:", e)
finally:
    if 'conn' in locals():
        conn.close()
