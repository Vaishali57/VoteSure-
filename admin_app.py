from flask import Flask, render_template, request, redirect, url_for, flash
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user
import sqlite3

app = Flask(__name__)
app.secret_key = "votesure_admin_secret"

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = "admin_login"


# ---------- DATABASE ----------
def get_db():
    # Use the same database as the main app
    return sqlite3.connect("users.db")


def init_db():
    """Initialize database with candidates table and migrate existing candidates"""
    db = get_db()
    cursor = db.cursor()

    # Create candidates table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS candidates (
            id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            symbol TEXT NOT NULL,
            label TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # Add constituency column if it doesn't exist
    cursor.execute("PRAGMA table_info('candidates')")
    cols = [r[1] for r in cursor.fetchall()]
    if "constituency" not in cols:
        try:
            cursor.execute("ALTER TABLE candidates ADD COLUMN constituency TEXT DEFAULT 'General'")
            db.commit()
            print("[ADMIN] Added constituency column to candidates table")
        except Exception as e:
            print(f"[ADMIN] Error adding constituency column: {e}")

    # Add area column if it doesn't exist
    if "area" not in cols:
        try:
            cursor.execute("ALTER TABLE candidates ADD COLUMN area TEXT DEFAULT 'General'")
            db.commit()
            print("[ADMIN] Added area column to candidates table")
        except Exception as e:
            print(f"[ADMIN] Error adding area column: {e}")

    # Add ward column if it doesn't exist
    if "ward" not in cols:
        try:
            cursor.execute("ALTER TABLE candidates ADD COLUMN ward TEXT DEFAULT 'General'")
            db.commit()
            print("[ADMIN] Added ward column to candidates table")
        except Exception as e:
            print(f"[ADMIN] Error adding ward column: {e}")

    # Check if candidates table is empty, if so, populate with default candidates
    cursor.execute("SELECT COUNT(*) FROM candidates")
    count = cursor.fetchone()[0]

    if count == 0:
        # Migrate hardcoded candidates to database
        default_candidates = [
            ("K1_M", "Bopanna CM", "images/bjp_logo.png", "BJP", "Kodagu", "Madikeri", "General", "images/candidates/m1.png"),
            ("K2_M", "Muthappa K", "images/congress_logo.png", "Congress", "Kodagu", "Madikeri", "General", "images/candidates/m2.png"),
            ("K3_M", "Appachu Ranjan", "images/jds_logo.png", "JDS", "Kodagu", "Madikeri", "General", "images/candidates/m3.png"),
            ("K1_V", "Ponnanna AS", "images/bjp_logo.png", "BJP", "Kodagu", "Virajpet", "General", "images/candidates/m2.png"),
            ("K2_V", "Biddappa N", "images/congress_logo.png", "Congress", "Kodagu", "Virajpet", "General", "images/candidates/m3.png"),
            ("K3_V", "Kushalappa Gowda", "images/jds_logo.png", "JDS", "Kodagu", "Virajpet", "General", "images/candidates/m1.png"),
            ("K1_S", "Subbaiah KV", "images/bjp_logo.png", "BJP", "Kodagu", "Somwarpet", "General", "images/candidates/m3.png"),
            ("K2_S", "Naveen Machaiah", "images/congress_logo.png", "Congress", "Kodagu", "Somwarpet", "General", "images/candidates/m1.png"),
            ("K3_S", "Someshwar Rao", "images/jds_logo.png", "JDS", "Kodagu", "Somwarpet", "General", "images/candidates/m2.png"),
            
            ("B1_J", "Ananth Kumar D", "images/bjp_logo.png", "BJP", "Bangalore", "Jayanagar", "General", "images/candidates/m3.png"),
            ("B2_J", "Ramalinga Reddy", "images/congress_logo.png", "Congress", "Bangalore", "Jayanagar", "General", "images/candidates/m1.png"),
            ("B3_J", "Siddaraju M", "images/jds_logo.png", "JDS", "Bangalore", "Jayanagar", "General", "images/candidates/m2.png"),
            ("B1_I", "Priya Krishna", "images/bjp_logo.png", "BJP", "Bangalore", "Indiranagar", "General", "images/candidates/m1.png"),
            ("B2_I", "Krishna Byre Gowda", "images/congress_logo.png", "Congress", "Bangalore", "Indiranagar", "General", "images/candidates/m3.png"),
            ("B3_I", "Narayana Swamy", "images/jds_logo.png", "JDS", "Bangalore", "Indiranagar", "General", "images/candidates/m2.png"),
            ("B1_W", "Vishwanath C", "images/bjp_logo.png", "BJP", "Bangalore", "Whitefield", "General", "images/candidates/m2.png"),
            ("B2_W", "Roshan Baig", "images/congress_logo.png", "Congress", "Bangalore", "Whitefield", "General", "images/candidates/m3.png"),
            ("B3_W", "Devane Gowda", "images/jds_logo.png", "JDS", "Bangalore", "Whitefield", "General", "images/candidates/m1.png"),

            ("U1_H", "Pralhad Joshi", "images/bjp_logo.png", "BJP", "Uttara Karnataka", "Hubli", "General", "images/candidates/m1.png"),
            ("U2_H", "DK Shivakumar", "images/congress_logo.png", "Congress", "Uttara Karnataka", "Hubli", "General", "images/candidates/m3.png"),
            ("U3_H", "Basavaraj Bommai", "images/jds_logo.png", "JDS", "Uttara Karnataka", "Hubli", "General", "images/candidates/m2.png"),
            ("U1_D", "Aravind Bellad", "images/bjp_logo.png", "BJP", "Uttara Karnataka", "Dharwad", "General", "images/candidates/m3.png"),
            ("U2_D", "Vinay Kulkarni", "images/congress_logo.png", "Congress", "Uttara Karnataka", "Dharwad", "General", "images/candidates/m1.png"),
            ("U3_D", "Kishore Kumar", "images/jds_logo.png", "JDS", "Uttara Karnataka", "Dharwad", "General", "images/candidates/m2.png"),
            ("U1_B", "Abhay Patil", "images/bjp_logo.png", "BJP", "Uttara Karnataka", "Belagavi", "General", "images/candidates/m1.png"),
            ("U2_B", "Satish Jarkiholi", "images/congress_logo.png", "Congress", "Uttara Karnataka", "Belagavi", "General", "images/candidates/m2.png"),
            ("U3_B", "Balachandra Rao", "images/jds_logo.png", "JDS", "Uttara Karnataka", "Belagavi", "General", "images/candidates/m3.png"),

            ("M1_S_1", "Rajesh Shetty", "images/bjp_logo.png", "BJP", "Mangalore", "Surathkal", "Ward 1", "images/candidates/m1.png"),
            ("M2_S_1", "Krishna Palemar", "images/congress_logo.png", "Congress", "Mangalore", "Surathkal", "Ward 1", "images/candidates/m2.png"),
            ("M3_S_1", "Kavitha Sanil", "images/jds_logo.png", "JDS", "Mangalore", "Surathkal", "Ward 1", "images/candidates/m3.png"),
            ("M1_S_2", "Praveen Chandra", "images/bjp_logo.png", "BJP", "Mangalore", "Surathkal", "Ward 2", "images/candidates/m2.png"),
            ("M2_S_2", "UT Khader", "images/congress_logo.png", "Congress", "Mangalore", "Surathkal", "Ward 2", "images/candidates/m3.png"),
            ("M3_S_2", "Ivan D'Souza", "images/jds_logo.png", "JDS", "Mangalore", "Surathkal", "Ward 2", "images/candidates/m1.png"),
            ("M1_S_3", "Vedavyas Kamath", "images/bjp_logo.png", "BJP", "Mangalore", "Surathkal", "Ward 3", "images/candidates/m3.png"),
            ("M2_S_3", "Ramanath Rai", "images/congress_logo.png", "Congress", "Mangalore", "Surathkal", "Ward 3", "images/candidates/m1.png"),
            ("M3_S_3", "BA Mohiuddin", "images/jds_logo.png", "JDS", "Mangalore", "Surathkal", "Ward 3", "images/candidates/m2.png"),
            ("M1_U_1", "Yogish Bhat", "images/bjp_logo.png", "BJP", "Mangalore", "Ullal", "Ward 1", "images/candidates/m1.png"),
            ("M2_U_1", "Abhayachandra Jain", "images/congress_logo.png", "Congress", "Mangalore", "Ullal", "Ward 1", "images/candidates/m2.png"),
            ("M3_U_1", "Vasanth Bangera", "images/jds_logo.png", "JDS", "Mangalore", "Ullal", "Ward 1", "images/candidates/m3.png"),
            ("M1_U_2", "Nalin Kumar", "images/bjp_logo.png", "BJP", "Mangalore", "Ullal", "Ward 2", "images/candidates/m3.png"),
            ("M2_U_2", "Mithun Rai", "images/congress_logo.png", "Congress", "Mangalore", "Ullal", "Ward 2", "images/candidates/m1.png"),
            ("M3_U_2", "Pushparaj Jain", "images/jds_logo.png", "JDS", "Mangalore", "Ullal", "Ward 2", "images/candidates/m2.png"),
            ("M1_U_3", "Angara S", "images/bjp_logo.png", "BJP", "Mangalore", "Ullal", "Ward 3", "images/candidates/m2.png"),
            ("M2_U_3", "Shakuntala Shetty", "images/congress_logo.png", "Congress", "Mangalore", "Ullal", "Ward 3", "images/candidates/m3.png"),
            ("M3_U_3", "Prabodh Rao", "images/jds_logo.png", "JDS", "Mangalore", "Ullal", "Ward 3", "images/candidates/m1.png"),
            ("M1_M_1", "Harish Kumar", "images/bjp_logo.png", "BJP", "Mangalore", "Moodabidri", "Ward 1", "images/candidates/m3.png"),
            ("M2_M_1", "Umanath Kotian", "images/congress_logo.png", "Congress", "Mangalore", "Moodabidri", "Ward 1", "images/candidates/m1.png"),
            ("M3_M_1", "Ashwin Pereira", "images/jds_logo.png", "JDS", "Mangalore", "Moodabidri", "Ward 1", "images/candidates/m2.png"),
            ("M1_M_2", "Sanjeeva Matandoor", "images/bjp_logo.png", "BJP", "Mangalore", "Moodabidri", "Ward 2", "images/candidates/m1.png"),
            ("M2_M_2", "Sudhakar Shetty", "images/congress_logo.png", "Congress", "Mangalore", "Moodabidri", "Ward 2", "images/candidates/m2.png"),
            ("M3_M_2", "Vasant poojary", "images/jds_logo.png", "JDS", "Mangalore", "Moodabidri", "Ward 2", "images/candidates/m3.png"),
            ("M1_M_3", "Bantwal Nayak", "images/bjp_logo.png", "BJP", "Mangalore", "Moodabidri", "Ward 3", "images/candidates/m2.png"),
            ("M2_M_3", "Janardhan Poojary", "images/congress_logo.png", "Congress", "Mangalore", "Moodabidri", "Ward 3", "images/candidates/m3.png"),
            ("M3_M_3", "Bhaskar Moily", "images/jds_logo.png", "JDS", "Mangalore", "Moodabidri", "Ward 3", "images/candidates/m1.png"),
        ]
        cursor.executemany(
            "INSERT INTO candidates (id, name, symbol, label, constituency, area, ward, photo) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            default_candidates,
        )
        db.commit()
        print("[ADMIN] Initialized candidates table with regional default candidates")

    db.close()


# Initialize database on startup
init_db()


def get_candidates():
    """Fetch all candidates from database"""
    db = get_db()
    cursor = db.cursor()
    
    # Check what columns exist so we handle old databases transparently
    cursor.execute("PRAGMA table_info('candidates')")
    cols = [r[1] for r in cursor.fetchall()]
    
    if "ward" in cols:
        cursor.execute("SELECT id, name, symbol, label, constituency, area, ward, photo FROM candidates ORDER BY constituency, area, ward, id")
        rows = cursor.fetchall()
        db.close()
        return [{"id": r[0], "name": r[1], "symbol": r[2], "label": r[3], "constituency": r[4], "area": r[5], "ward": r[6], "photo": r[7]} for r in rows]
    elif "area" in cols:
        cursor.execute("SELECT id, name, symbol, label, constituency, area FROM candidates ORDER BY constituency, area, id")
        rows = cursor.fetchall()
        db.close()
        return [{"id": r[0], "name": r[1], "symbol": r[2], "label": r[3], "constituency": r[4], "area": r[5], "ward": "General", "photo": "images/candidates/m1.png"} for r in rows]
    elif "constituency" in cols:
        cursor.execute("SELECT id, name, symbol, label, constituency FROM candidates ORDER BY constituency, id")
        rows = cursor.fetchall()
        db.close()
        return [{"id": r[0], "name": r[1], "symbol": r[2], "label": r[3], "constituency": r[4], "area": "General", "ward": "General", "photo": "images/candidates/m1.png"} for r in rows]
    else:
        cursor.execute("SELECT id, name, symbol, label FROM candidates ORDER BY id")
        rows = cursor.fetchall()
        db.close()
        return [{"id": r[0], "name": r[1], "symbol": r[2], "label": r[3], "constituency": "General", "area": "General", "ward": "General", "photo": "images/candidates/m1.png"} for r in rows]


# ---------- ADMIN USER CLASS ----------
class AdminUser(UserMixin):
    def __init__(self, id, role):
        self.id = id
        self.role = role


@login_manager.user_loader
def load_user(user_id):
    db = get_db()
    cursor = db.cursor()
    cursor.execute("SELECT id, role FROM users WHERE id=?", (user_id,))
    user = cursor.fetchone()
    db.close()
    if user and user[1] == "admin":
        return AdminUser(user[0], user[1])
    return None


# ---------- ROUTES ----------


@app.route("/")
@login_required
def dashboard():
    db = get_db()
    cursor = db.cursor()

    # Get voting statistics
    cursor.execute("SELECT COUNT(*) FROM votes")
    total_votes = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM users WHERE role='voter'")
    total_voters = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM users WHERE role='voter' AND voted=1")
    voters_who_voted = cursor.fetchone()[0]

    pending_voters = total_voters - voters_who_voted

    db.close()

    candidates = get_candidates()

    return render_template(
        "admin.html",
        total_votes=total_votes,
        total_voters=total_voters,
        voters_who_voted=voters_who_voted,
        pending_voters=pending_voters,
        candidates=candidates,
    )


@app.route("/login", methods=["GET", "POST"])
def admin_login():
    if request.method == "POST":
        email = request.form.get("email").strip().lower()
        password = request.form.get("password")

        db = get_db()
        cursor = db.cursor()
        cursor.execute("SELECT id, password, role FROM users WHERE id=?", (email,))
        user = cursor.fetchone()
        db.close()

        if user and user[1] == password and user[2] == "admin":
            user_obj = AdminUser(user[0], user[2])
            login_user(user_obj)
            return redirect(url_for("dashboard"))
        else:
            flash("Invalid admin credentials or insufficient permissions.")
            return redirect(url_for("admin_login"))

    return render_template("admin_login.html")


@app.route("/results")
@login_required
def results():
    db = get_db()
    cursor = db.cursor()
    cursor.execute("SELECT candidate, COUNT(*) FROM votes GROUP BY candidate")
    data = cursor.fetchall()

    cursor.execute("SELECT COUNT(*) FROM votes")
    total_votes = cursor.fetchone()[0]

    db.close()

    votes = {row[0]: row[1] for row in data}
    candidates = get_candidates()

    # Calculate percentages
    results_data = []
    for c in candidates:
        vote_count = votes.get(c["id"], 0)
        percentage = (vote_count / total_votes * 100) if total_votes > 0 else 0
        results_data.append(
            {
                "id": c["id"],
                "name": c["name"],
                "symbol": c["symbol"],
                "label": c["label"],
                "constituency": c.get("constituency", "General"),
                "area": c.get("area", "General"),
                "ward": c.get("ward", "General"),
                "photo": c.get("photo", "images/candidates/m1.png"),
                "votes": vote_count,
                "percentage": round(percentage, 1),
            }
        )

    # Sort by votes descending
    results_data.sort(key=lambda x: x["votes"], reverse=True)

    return render_template(
        "admin_results.html", results=results_data, total_votes=total_votes
    )


# ---------- CANDIDATE MANAGEMENT ----------


@app.route("/manage_candidates")
@login_required
def manage_candidates():
    candidates = get_candidates()
    return render_template("manage_candidates.html", candidates=candidates)


@app.route("/add_candidate", methods=["POST"])
@login_required
def add_candidate():
    candidate_id = request.form.get("id", "").strip().upper()
    name = request.form.get("name", "").strip()
    symbol = request.form.get("symbol", "").strip()
    label = request.form.get("label", "").strip()
    constituency = request.form.get("constituency", "General").strip()
    area = request.form.get("area", "General").strip()
    ward = request.form.get("ward", "General").strip()

    if not candidate_id or not name or not symbol or not label or not constituency or not area or not ward:
        flash("All fields are required!")
        return redirect(url_for("manage_candidates"))

    db = get_db()
    cursor = db.cursor()

    # Check if ID already exists
    cursor.execute("SELECT id FROM candidates WHERE id=?", (candidate_id,))
    if cursor.fetchone():
        db.close()
        flash(f"Candidate ID '{candidate_id}' already exists!")
        return redirect(url_for("manage_candidates"))

    try:
        cursor.execute(
            "INSERT INTO candidates (id, name, symbol, label, constituency, area, ward) VALUES (?, ?, ?, ?, ?, ?, ?)",
            (candidate_id, name, symbol, label, constituency, area, ward),
        )
        db.commit()
        flash(f"✅ Candidate '{name}' added successfully!")
    except Exception as e:
        db.rollback()
        flash(f"Error adding candidate: {e}")
    finally:
        db.close()

    return redirect(url_for("manage_candidates"))


@app.route("/edit_candidate/<candidate_id>", methods=["GET", "POST"])
@login_required
def edit_candidate(candidate_id):
    db = get_db()
    cursor = db.cursor()

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        symbol = request.form.get("symbol", "").strip()
        label = request.form.get("label", "").strip()
        constituency = request.form.get("constituency", "General").strip()
        area = request.form.get("area", "General").strip()
        ward = request.form.get("ward", "General").strip()

        if not name or not symbol or not label or not constituency or not area or not ward:
            flash("All fields are required!")
            return redirect(url_for("edit_candidate", candidate_id=candidate_id))

        try:
            cursor.execute(
                "UPDATE candidates SET name=?, symbol=?, label=?, constituency=?, area=?, ward=? WHERE id=?",
                (name, symbol, label, constituency, area, ward, candidate_id),
            )
            db.commit()
            flash("✅ Candidate updated successfully!")
            db.close()
            return redirect(url_for("manage_candidates"))
        except Exception as e:
            db.rollback()
            db.close()
            flash(f"Error updating candidate: {e}")
            return redirect(url_for("edit_candidate", candidate_id=candidate_id))

    # GET request - show edit form
    
    # Safely query existing row depending on schema
    cursor.execute("PRAGMA table_info('candidates')")
    cols = [r[1] for r in cursor.fetchall()]
    
    if "ward" in cols:
        cursor.execute("SELECT id, name, symbol, label, constituency, area, ward FROM candidates WHERE id=?", (candidate_id,))
    elif "area" in cols:
        cursor.execute("SELECT id, name, symbol, label, constituency, area FROM candidates WHERE id=?", (candidate_id,))
    elif "constituency" in cols:
        cursor.execute("SELECT id, name, symbol, label, constituency FROM candidates WHERE id=?", (candidate_id,))
    else:
        cursor.execute("SELECT id, name, symbol, label FROM candidates WHERE id=?", (candidate_id,))
        
    row = cursor.fetchone()
    db.close()

    if not row:
        flash("Candidate not found!")
        return redirect(url_for("manage_candidates"))

    candidate = {
        "id": row[0], 
        "name": row[1], 
        "symbol": row[2], 
        "label": row[3], 
        "constituency": row[4] if len(row) > 4 else "General",
        "area": row[5] if len(row) > 5 else "General",
        "ward": row[6] if len(row) > 6 else "General"
    }
    return render_template("edit_candidate.html", candidate=candidate)


@app.route("/delete_candidate/<candidate_id>", methods=["POST"])
@login_required
def delete_candidate(candidate_id):
    db = get_db()
    cursor = db.cursor()

    try:
        cursor.execute("DELETE FROM candidates WHERE id=?", (candidate_id,))
        db.commit()
        flash("✅ Candidate deleted successfully!")
    except Exception as e:
        db.rollback()
        flash(f"Error deleting candidate: {e}")
    finally:
        db.close()

    return redirect(url_for("manage_candidates"))


# ---------- VOTER MANAGEMENT ----------


@app.route("/view_voters")
@login_required
def view_voters():
    db = get_db()
    cursor = db.cursor()
    cursor.execute("""
        SELECT name, email, phone, voter_id, voted, voted_time, voted_location
        FROM users 
        WHERE role='voter'
        ORDER BY name
    """)
    rows = cursor.fetchall()
    db.close()

    voters = []
    for r in rows:
        voters.append(
            {
                "name": r[0],
                "email": r[1],
                "phone": r[2],
                "voter_id": r[3],
                "voted": r[4],
                "voted_time": r[5] if r[5] else "N/A",
                "voted_location": r[6] if r[6] else "N/A"
            }
        )

    return render_template("view_voters.html", voters=voters)


@app.route("/voting_status")
@login_required
def voting_status():
    db = get_db()
    cursor = db.cursor()

    # Get voters who have voted
    cursor.execute("""
        SELECT name, email, voter_id 
        FROM users 
        WHERE role='voter' AND voted=1
        ORDER BY name
    """)
    voted_rows = cursor.fetchall()

    # Get voters who haven't voted
    cursor.execute("""
        SELECT name, email, voter_id 
        FROM users 
        WHERE role='voter' AND voted=0
        ORDER BY name
    """)
    not_voted_rows = cursor.fetchall()

    db.close()

    voted = [{"name": r[0], "email": r[1], "voter_id": r[2]} for r in voted_rows]
    not_voted = [
        {"name": r[0], "email": r[1], "voter_id": r[2]} for r in not_voted_rows
    ]

    return render_template(
        "voting_status.html",
        voted=voted,
        not_voted=not_voted,
        total_voted=len(voted),
        total_not_voted=len(not_voted),
    )


@app.route("/upload_faces")
@login_required
def upload_faces():
    """Show page to upload face images for voters"""
    db = get_db()
    cursor = db.cursor()
    cursor.execute("""
        SELECT name, email, voter_id, face_image 
        FROM users 
        WHERE role='voter'
        ORDER BY name
    """)
    rows = cursor.fetchall()
    db.close()

    voters = []
    for r in rows:
        voter = {
            "name": r[0],
            "email": r[1],
            "voter_id": r[2],
            "has_face": r[3] is not None and r[3] != "",
            "face_preview": None,
        }

        # Generate preview if face exists
        if voter["has_face"]:
            # Extract base64 data (remove data:image/jpeg;base64, prefix if present)
            face_data = r[3]
            if "," in face_data:
                face_data = face_data.split(",")[1]
            voter["face_preview"] = face_data

        voters.append(voter)

    return render_template("upload_faces.html", voters=voters)


@app.route("/upload_face", methods=["POST"])
@login_required
def upload_face():
    """Handle face image upload for a voter"""
    import base64

    voter_email = request.form.get("voter_email")
    face_file = request.files.get("face_image")

    if not voter_email or not face_file:
        flash("Missing voter email or image file!")
        return redirect(url_for("upload_faces"))

    # Read and convert image to base64
    try:
        image_data = face_file.read()
        base64_image = base64.b64encode(image_data).decode("utf-8")
        # Add data URL prefix for consistency with webcam captures
        face_data_url = f"data:image/jpeg;base64,{base64_image}"

        # Update database
        db = get_db()
        cursor = db.cursor()
        cursor.execute(
            "UPDATE users SET face_image=? WHERE id=? AND role='voter'",
            (face_data_url, voter_email),
        )

        if cursor.rowcount > 0:
            db.commit()
            flash(f"✅ Face image uploaded successfully for {voter_email}")
        else:
            flash(f"❌ Voter not found: {voter_email}")

        db.close()
    except Exception as e:
        flash(f"❌ Error uploading image: {e}")

    return redirect(url_for("upload_faces"))


@app.route("/logout")
@login_required
def logout():
    logout_user()
    return redirect(url_for("admin_login"))


if __name__ == "__main__":
    # Run on Port 5001 for separation
    app.run(debug=True, port=5001)
