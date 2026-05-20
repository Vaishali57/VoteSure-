import sqlite3

def init_aadhar_db():
    try:
        db = sqlite3.connect("aadhar.db")
        cursor = db.cursor()
        
        # Create table for pre-authorized Aadhar Numbers
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS aadhar_numbers (
                aadhar_number TEXT PRIMARY KEY
            )
        """)
        
        # 20 validly formatted sample Aadhar numbers (XXXX XXXX XXXX)
        sample_aadhars = [
            ("1234 5678 9012",),
            ("2345 6789 0123",),
            ("3456 7890 1234",),
            ("4567 8901 2345",),
            ("5678 9012 3456",),
            ("6789 0123 4567",),
            ("7890 1234 5678",),
            ("8901 2345 6789",),
            ("9012 3456 7890",),
            ("0123 4567 8901",),
            ("1111 2222 3333",),
            ("4444 5555 6666",),
            ("7777 8888 9999",),
            ("1212 3434 5656",),
            ("8989 0101 2323",),
            ("4545 6767 8989",),
            ("9876 5432 1098",),
            ("8765 4321 0987",),
            ("7654 3210 9876",),
            ("6543 2109 8765",),
        ]
        
        cursor.executemany(
            "INSERT OR IGNORE INTO aadhar_numbers (aadhar_number) VALUES (?)", sample_aadhars
        )
        
        db.commit()
        print("Successfully created aadhar.db with 20 sample Aadhar numbers.")
        
    except Exception as e:
        print(f"Error creating aadhar.db: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    init_aadhar_db()
