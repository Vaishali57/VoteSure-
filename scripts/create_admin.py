"""
Create Admin User Script
This script creates an admin user in the database for VoteSure+ admin panel access.
"""

import sqlite3

def create_admin_user():
    # Connect to database
    conn = sqlite3.connect('users.db')
    cursor = conn.cursor()
    
    # Admin credentials
    admin_email = 'admin@votesure.com'
    admin_password = 'admin123'  # Change this to a secure password
    
    # Check if admin already exists
    cursor.execute('SELECT id FROM users WHERE id=?', (admin_email,))
    if cursor.fetchone():
        print(f"❌ Admin user '{admin_email}' already exists!")
        conn.close()
        return
    
    # Create admin user
    try:
        cursor.execute('''
            INSERT INTO users (id, password, role, voted, name, email, phone, voter_id)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            admin_email,
            admin_password,
            'admin',
            0,
            'Admin User',
            admin_email,
            '+919999999999',
            'ADMIN001'
        ))
        conn.commit()
        print("✅ Admin user created successfully!")
        print(f"\n📧 Email: {admin_email}")
        print(f"🔑 Password: {admin_password}")
        print(f"\n🌐 Login at: http://localhost:5001/login")
        print("\n⚠️  IMPORTANT: Change the default password after first login!")
    except Exception as e:
        print(f"❌ Error creating admin user: {e}")
        conn.rollback()
    finally:
        conn.close()

if __name__ == '__main__':
    create_admin_user()
