from flask import Flask, render_template, request, redirect, url_for, flash, session
from flask_login import (
    LoginManager,
    UserMixin,
    login_user,
    login_required,
    logout_user,
    current_user,
)
import sqlite3
import random
import string
from datetime import datetime, timedelta
import os
import firebase_admin
from firebase_admin import auth as firebase_auth, credentials as firebase_credentials
import cv2
import numpy as np
import base64
from io import BytesIO
from PIL import Image

app = Flask(__name__)
app.secret_key = "votesure_secret"

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = "login"

# Store OTP in session temporarily
otp_store = {}
mock_otps = {}
# Store password reset tokens temporarily
reset_tokens = {}


# Function to get candidates from database (managed by admin)
def get_candidates():
    """Fetch all candidates from database"""
    db = get_db()
    cursor = db.cursor()
    cursor.execute("PRAGMA table_info('candidates')")
    cols = [r[1] for r in cursor.fetchall()]
    if "ward" in cols:
        cursor.execute("SELECT id, name, symbol, label, constituency, area, ward, photo FROM candidates ORDER BY constituency, area, ward, id")
        rows = cursor.fetchall()
        db.close()
        return [{"id": r[0], "name": r[1], "symbol": r[2], "label": r[3], "constituency": r[4], "area": r[5], "ward": r[6], "photo": r[7]} for r in rows]
    elif "area" in cols:
        db.close()
        return [{"id": r[0], "name": r[1], "symbol": r[2], "label": r[3], "constituency": r[4], "area": r[5], "ward": "General"} for r in rows]
    elif "constituency" in cols:
        cursor.execute("SELECT id, name, symbol, label, constituency FROM candidates ORDER BY constituency, id")
        rows = cursor.fetchall()
        db.close()
        return [{"id": r[0], "name": r[1], "symbol": r[2], "label": r[3], "constituency": r[4], "area": "General", "ward": "General"} for r in rows]
    else:
        cursor.execute("SELECT id, name, symbol, label FROM candidates ORDER BY id")
        rows = cursor.fetchall()
        db.close()
        return [{"id": r[0], "name": r[1], "symbol": r[2], "label": r[3], "constituency": "General", "area": "General", "ward": "General"} for r in rows]


# ---------- DATABASE ----------
def get_db():
    return sqlite3.connect("users.db")


def init_db():
    db = get_db()
    cursor = db.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id TEXT PRIMARY KEY,
            password TEXT,
            role TEXT,
            voted INTEGER,
            name TEXT,
            email TEXT,
            phone TEXT,
            voter_id TEXT
        )
    """)
    # ensure face_image column exists
    cursor.execute("PRAGMA table_info('users')")
    cols = [r[1] for r in cursor.fetchall()]
    if "face_image" not in cols:
        try:
            cursor.execute("ALTER TABLE users ADD COLUMN face_image TEXT")
        except Exception:
            pass
    if "firebase_uid" not in cols:
        try:
            cursor.execute("ALTER TABLE users ADD COLUMN firebase_uid TEXT")
        except Exception:
            pass
    if "face_verified" not in cols:
        try:
            cursor.execute(
                "ALTER TABLE users ADD COLUMN face_verified INTEGER DEFAULT 0"
            )
        except Exception:
            pass
    if "voted_time" not in cols:
        try:
            cursor.execute("ALTER TABLE users ADD COLUMN voted_time TEXT")
        except Exception:
            pass
    if "voted_location" not in cols:
        try:
            cursor.execute("ALTER TABLE users ADD COLUMN voted_location TEXT")
        except Exception:
            pass
    if "profile_image" not in cols:
        try:
            cursor.execute("ALTER TABLE users ADD COLUMN profile_image TEXT")
        except Exception:
            pass
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS votes (
            candidate TEXT
        )
    """)

    db.commit()
    db.close()


import smtplib
from email.mime.text import MIMEText


# ---------- OTP FUNCTIONS ----------
def generate_otp(length=6):
    """Generate a random OTP"""
    return "".join(random.choices(string.digits, k=length))


def send_otp_email(email, otp):
    """Send OTP via Email using SMTP"""
    # CREDENTIALS
    sender_email = "vaishunaik498@gmail.com"
    sender_password = "gyfv hkee zmqn owsf"  # App Password

    subject = "VoteSure+ Verification Code"
    body = f"Hello,\n\nYour OTP for VoteSure+ registration is: {otp}\n\nThis code is valid for 10 minutes.\n\nRegrads,\nVoteSure+ Team"

    msg = MIMEText(body)
    msg["Subject"] = subject
    msg["From"] = f"VoteSure+ <{sender_email}>"
    msg["To"] = email

    try:
        # Connect to Gmail SMTP server
        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
            server.login(sender_email, sender_password)
            server.sendmail(sender_email, email, msg.as_string())
        print(f"\n[EMAIL SUCCESS] OTP {otp} sent to {email}\n")
        return True, None
    except Exception as e:
        print(f"\n[EMAIL FAILED] Could not send to {email}. Error: {e}\n")
        # FALLBACK FOR DEMO: Print OTP to console so user can still proceed
        print(f"!!! DEMO MODE - YOUR OTP IS: {otp} !!!")
        return (
            False,
            otp,
        )  # Return False and the OTP to allow registration to proceed in demo mode


def generate_token(length=32):
    return "".join(random.choices(string.ascii_letters + string.digits, k=length))


def send_reset_link(email, token):
    """Send Password Reset Link via Email"""
    reset_url = url_for("reset_password", token=token, _external=True)

    sender_email = "kaushikmg2000@gmail.com"  # REPLACE WITH YOUR EMAIL
    sender_password = "sgcb vmow pdsy pwla"  # REPLACE WITH YOUR APP PASSWORD

    subject = "VoteSure+ Password Reset"
    body = f"Click the link below to reset your password:\n{reset_url}\n\nIf you did not request this, please ignore this email."

    msg = MIMEText(body)
    msg["Subject"] = subject
    msg["From"] = "VoteSure+ <" + sender_email + ">"
    msg["To"] = email

    try:
        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
            server.login(sender_email, sender_password)
            server.sendmail(sender_email, email, msg.as_string())
        print(f"[RESET] Link sent to {email}")
        return True
    except Exception as e:
        print(f"[RESET ERROR] Failed to send to {email}: {e}")
        return False


@app.route("/forgot", methods=["GET", "POST"])
def forgot_password():
    if request.method == "POST":
        email = request.form.get("email")
        if not email:
            flash("Please enter your registered email.")
            return redirect(url_for("forgot_password"))

        db = get_db()
        cursor = db.cursor()
        cursor.execute("SELECT id FROM users WHERE id=?", (email,))
        user = cursor.fetchone()
        db.close()

        if not user:
            flash("If that email is registered, a reset link has been sent.")
            return redirect(url_for("login"))

        token = generate_token()
        reset_tokens[token] = {
            "email": email,
            "expires": datetime.utcnow() + timedelta(hours=1),
        }
        send_reset_link(email, token)
        flash("A password reset link has been sent to your email (mock).")
        return redirect(url_for("login"))

    return render_template("forgot.html")


@app.route("/reset_password/<token>", methods=["GET", "POST"])
def reset_password(token):
    info = reset_tokens.get(token)
    if not info:
        flash("Invalid or expired reset link.")
        return redirect(url_for("login"))

    if info["expires"] < datetime.utcnow():
        del reset_tokens[token]
        flash("Reset link has expired.")
        return redirect(url_for("forgot_password"))

    if request.method == "POST":
        password = request.form.get("password")
        confirm = request.form.get("confirm_password")
        if not password or password != confirm:
            flash("Passwords do not match or are empty.")
            return redirect(url_for("reset_password", token=token))

        email = info["email"]
        db = get_db()
        cursor = db.cursor()
        try:
            cursor.execute("UPDATE users SET password=? WHERE id=?", (password, email))
            db.commit()
            flash("Your password has been reset. Please login.")
            del reset_tokens[token]
            return redirect(url_for("login"))
        except Exception as e:
            db.rollback()
            flash(f"Error: {e}")
        finally:
            db.close()

    return render_template("reset_password.html", token=token)


init_db()


# Add default admin user
def add_admin_user():
    db = get_db()
    cursor = db.cursor()
    try:
        cursor.execute("SELECT id FROM users WHERE id=?", ("admin@votesure.com",))
        if not cursor.fetchone():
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
            print("[ADMIN] Created default admin account: admin@votesure.com / admin123")
    except Exception as e:
        print(f"[ADMIN] Error: {e}")
    finally:
        db.close()


add_admin_user()

# Initialize Firebase Admin if service account present
FIREBASE_SA_PATH = os.path.join(
    os.path.dirname(__file__), "firebase_service_account.json"
)
if os.path.exists(FIREBASE_SA_PATH):
    try:
        cred = firebase_credentials.Certificate(FIREBASE_SA_PATH)
        firebase_admin.initialize_app(cred)
    except Exception as e:
        print("Warning: failed to initialize Firebase Admin:", e)
else:
    print(
        "Firebase service account not found; /verify-user will fail until configured."
    )


# ---------- USER CLASS ----------
class User(UserMixin):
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
    if user:
        return User(user[0], user[1])
    return None


# ---------- ROUTES ----------


@app.route("/")
def home():
    if current_user.is_authenticated:
        db = get_db()
        cursor = db.cursor()
        cursor.execute(
            "SELECT name, email, voter_id, phone, role, profile_image FROM users WHERE id=?",
            (current_user.id,),
        )
        user_row = cursor.fetchone()
        db.close()

        if user_row:
            user_data = {
                "name": user_row[0],
                "email": user_row[1],
                "voter_id": user_row[2],
                "phone": user_row[3],
                "role": user_row[4],
                "profile_image": user_row[5],
            }
            return render_template("home.html", user=user_data)

    return render_template("home.html")


@app.route("/about")
def about():
    return render_template("about.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        # collect form values
        name = request.form.get("name")
        email = request.form.get("email", "").strip().lower()
        phone = request.form.get("phone", "").strip()
        voter_id = request.form.get("voter_id", "").strip().upper()
        password = request.form.get("password")
        confirm = request.form.get("confirm_password")

        import base64

        profile_image_b64 = request.form.get("profile_image_b64")
        if not profile_image_b64:
            flash("Profile image is required!")
            return redirect(url_for("register"))

        if not email or not password or not phone or not voter_id or not name:
            flash("All fields are required!")
            return redirect(url_for("register"))

        if password != confirm:
            flash("Passwords do not match!")
            return redirect(url_for("register"))

        # Validate Phone Number (Exactly 10 digits, Indian only heuristic)
        import re

        if not re.match(r"^\d{10}$", phone):
            flash("Phone number must be exactly 10 digits!")
            return redirect(url_for("register"))

        # Standardize phone format
        formatted_phone = "+91" + phone

        # Validate Aadhar Number Format (12 digits with spaces)
        if not re.match(r"^\d{4}\s\d{4}\s\d{4}$", voter_id):
            flash("Invalid Aadhar Number format! Must be 12 digits like 'XXXX XXXX XXXX'.")
            return redirect(url_for("register"))

        db = get_db()
        cursor = db.cursor()

        # Check if Aadhar Number is eligible from aadhar.db
        db_aadhar = sqlite3.connect("aadhar.db")
        cursor_aadhar = db_aadhar.cursor()
        cursor_aadhar.execute("SELECT 1 FROM aadhar_numbers WHERE aadhar_number=?", (voter_id,))
        if not cursor_aadhar.fetchone():
            db_aadhar.close()
            db.close()
            flash(
                f"Aadhar Number '{voter_id}' is not found in eligible list! Please provide a valid Aadhar Number."
            )
            return redirect(url_for("register"))
        db_aadhar.close()

        # Check if Aadhar is already registered
        cursor.execute("SELECT 1 FROM users WHERE voter_id=?", (voter_id,))
        if cursor.fetchone():
            db.close()
            flash("This Aadhar Number is already registered!")
            return redirect(url_for("register"))

        # Check if email is already registered
        cursor.execute("SELECT 1 FROM users WHERE id=?", (email,))
        if cursor.fetchone():
            db.close()
            flash("Email already registered!")
            return redirect(url_for("register"))

        db.close()

        # Generate and send OTP via Email
        otp = generate_otp()
        otp_store[email] = {
            "otp": otp,
            "phone": formatted_phone,
            "name": name,
            "voter_id": voter_id,
            "password": password,
            "profile_image": profile_image_b64,
        }

        success, sent_otp = send_otp_email(email, otp)
        if success:
            flash(f"OTP sent to {email}. Please check your inbox.")
            return redirect(url_for("verify_otp", email=email))
        elif sent_otp:
            # DEMO MODE: Email failed, show OTP in flash
            flash(f"⚠️ Demo Mode: Email failed. Your OTP is: {sent_otp}")
            return redirect(url_for("verify_otp", email=email))
        else:
            flash("Failed to send OTP email. Please try again.")
            return redirect(url_for("register"))

    return render_template("register.html")


@app.route("/verify_otp", methods=["GET", "POST"])
def verify_otp():
    email_raw = request.args.get("email") or request.form.get("email") or ""
    email = email_raw.strip().lower()

    if not email or email not in otp_store:
        flash("Invalid registration session! Please register again.")
        return redirect(url_for("register"))

    if request.method == "POST":
        entered_otp = request.form.get("otp")

        if entered_otp == otp_store[email]["otp"]:
            # OTP verified, proceed to face capture to get reference photo
            session["pending_email"] = email
            flash("OTP verified. Please capture your face for identity registration.")
            return redirect(url_for("capture_face", email=email))
        else:
            flash("❌ Invalid OTP. Try again.")
            return redirect(url_for("verify_otp", email=email))

    return render_template(
        "verify_otp.html", email=email, phone=otp_store[email]["phone"]
    )


@app.route("/capture_face")
def capture_face():
    email = request.args.get("email") or session.get("pending_email")
    if not email or email not in otp_store:
        flash("No pending registration found.")
        return redirect(url_for("register"))
    return render_template("capture_face.html", email=email)


@app.route("/capture_login_face")
@login_required
def capture_login_face():
    if current_user.role == 'admin':
        return redirect(url_for("home"))
    return render_template("capture_login_face.html", email=current_user.id)


@app.route("/api/save_login_face", methods=["POST"])
@login_required
def api_save_login_face():
    face_image = request.form.get("face_image")
    if not face_image:
        flash("No face image captured!")
        return redirect(url_for("capture_login_face"))
    
    db = get_db()
    cursor = db.cursor()
    try:
        cursor.execute(
            "UPDATE users SET face_image=?, face_verified=0 WHERE id=?",
            (face_image, current_user.id),
        )
        db.commit()
    except Exception as e:
        db.rollback()
        flash(f"Error saving face: {e}")
        return redirect(url_for("capture_login_face"))
    finally:
        db.close()
        
    return redirect(url_for("home"))


@app.route("/complete_registration", methods=["POST"])
def complete_registration():
    email = request.form.get("email")
    face_image = request.form.get("face_image")
    if not email or email not in otp_store:
        flash("Registration session invalid.")
        return redirect(url_for("register"))

    info = otp_store[email]
    db = get_db()
    cursor = db.cursor()
    try:
        cursor.execute(
            "INSERT INTO users (id, password, role, voted, name, email, phone, voter_id, face_image, face_verified, profile_image) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (
                email,
                info["password"],
                "voter",
                0,
                info["name"],
                email,
                info["phone"],
                info["voter_id"],
                face_image,
                0,
                info.get("profile_image"),
            ),
        )
        db.commit()
        # Auto-login the user
        del otp_store[email]
        session.pop("pending_email", None)
        try:
            login_user(User(email, "voter"))
        except Exception:
            flash("✅ Registration complete. Please login.")
            return redirect(url_for("login"))

        flash("✅ Registration successful!")
        return redirect(url_for("vote"))
    except Exception as e:
        db.rollback()
        flash(f"Error during registration: {e}")
        return redirect(url_for("register"))
    finally:
        db.close()


@app.route("/shortlisted", methods=["GET", "POST"])
@login_required
def shortlisted():
    db = get_db()
    cursor = db.cursor()
    cursor.execute(
        "SELECT face_verified, voted FROM users WHERE id=?", (current_user.id,)
    )
    row = cursor.fetchone()

    if not row:
        db.close()
        return redirect(url_for("home"))

    is_verified, already_voted = row[0], row[1]

    if already_voted:
        db.close()
        flash("You have already voted!")
        return redirect(url_for("home"))

    # If not verified and it's a POST request (trying to vote),
    # redirect to verification. Allow GET (viewing) for now.
    if not is_verified and request.method == "POST":
        db.close()
        return redirect(url_for("verify_before_vote"))

    # User is verified and hasn't voted
    candidates = get_candidates()

    if request.method == "POST":
        selected = request.form.get("candidate")
        if selected:
            cursor.execute("INSERT INTO votes VALUES (?)", (selected,))
            cursor.execute("UPDATE users SET voted=1 WHERE id=?", (current_user.id,))
            db.commit()
            db.close()
            return redirect(url_for("vote_success"))
        else:
            flash("No candidate selected!")

    db.close()
    print(
        f"[DEBUG] Rendering shortlisted with {len(candidates)} candidates for {current_user.id}"
    )
    return render_template(
        "shortlisted_candidates.html",
        candidates=candidates,
        current_user_verified=is_verified,
    )


@app.route("/profile")
@login_required
def profile():
    db = get_db()
    cursor = db.cursor()
    cursor.execute(
        "SELECT name, email, phone, voter_id, profile_image FROM users WHERE id=?",
        (current_user.id,),
    )
    user_data = cursor.fetchone()
    db.close()

    if not user_data:
        flash("User profile not found.")
        return redirect(url_for("home"))

    user = {
        "name": user_data[0],
        "email": user_data[1],
        "phone": user_data[2],
        "voter_id": user_data[3],
        "profile_image": user_data[4],
    }
    return render_template("profile.html", user=user)


@app.route("/complete_registration_api", methods=["POST"])
def complete_registration_api():
    # JSON API version used by the capture UI (AJAX)
    data = request.get_json() or {}
    email = data.get("email")
    face_image = data.get("face_image")  # base64 data URL (optional)
    if not email or email not in otp_store:
        return {"ok": False, "error": "Registration session invalid."}, 400

    info = otp_store[email]
    db = get_db()
    cursor = db.cursor()
    try:
        face_img_value = face_image if face_image else None
        cursor.execute(
            "INSERT INTO users (id, password, role, voted, name, email, phone, voter_id, face_image, profile_image) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (
                email,
                info["password"],
                "voter",
                0,
                info["name"],
                email,
                info["phone"],
                info["voter_id"],
                face_img_value,
                info.get("profile_image"),
            ),
        )
        db.commit()
        del otp_store[email]
        session.pop("pending_email", None)
        try:
            login_user(User(email, "voter"))
        except Exception:
            return {"ok": True, "message": "Registration complete. Please login."}
        return {"ok": True, "redirect": url_for("vote")}
    except Exception as e:
        db.rollback()
        return {"ok": False, "error": str(e)}, 500
    finally:
        db.close()


@app.route("/user_face")
@login_required
def user_face():
    db = get_db()
    cursor = db.cursor()
    cursor.execute("SELECT face_image FROM users WHERE id=?", (current_user.id,))
    row = cursor.fetchone()
    db.close()
    if not row or not row[0]:
        return {"face_image": None}, 404
    return {"face_image": row[0]}


@app.route("/verify-user", methods=["POST"])
def verify_user():
    if not firebase_admin._apps:
        return {"ok": False, "error": "Firebase admin not configured on server"}, 500

    data = request.get_json() or {}
    id_token = data.get("idToken") or data.get("id_token") or data.get("token")
    if not id_token:
        return {"ok": False, "error": "No ID token provided"}, 400

    try:
        decoded = firebase_auth.verify_id_token(id_token)
    except Exception as e:
        return {"ok": False, "error": f"Invalid token: {e}"}, 401

    uid = decoded.get("uid")
    phone = decoded.get("phone_number")

    db = get_db()
    cursor = db.cursor()
    user_row = None
    if uid:
        cursor.execute("SELECT id, role, voted FROM users WHERE firebase_uid=?", (uid,))
        user_row = cursor.fetchone()
    if not user_row and phone:
        cursor.execute("SELECT id, role, voted FROM users WHERE phone=?", (phone,))
        user_row = cursor.fetchone()

    if not user_row:
        db.close()
        return {"ok": False, "error": "User not registered"}, 403

    user_id, role, voted = user_row[0], user_row[1], user_row[2]
    if voted:
        db.close()
        return {"ok": False, "error": "User already voted"}, 403

    # persist firebase_uid if missing
    if uid:
        cursor.execute("UPDATE users SET firebase_uid=? WHERE id=?", (uid, user_id))
        db.commit()

    db.close()

    # log the user in
    login_user(User(user_id, role))
    if role == "admin":
        return {"ok": True, "redirect": url_for("home")}
    return {"ok": True, "redirect": url_for("capture_login_face")}


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        # use email as the login identifier
        email = request.form.get("email").strip().lower()
        password = request.form.get("password")

        db = get_db()
        cursor = db.cursor()
        cursor.execute("SELECT id, password, role FROM users WHERE id=?", (email,))
        user = cursor.fetchone()
        db.close()

        if user and user[1] == password:
            user_obj = User(user[0], user[2])
            login_user(user_obj)
            if user[2] == "admin":
                return redirect(url_for("home"))
            return redirect(url_for("capture_login_face"))
        else:
            flash("Invalid email or password")
            return redirect(url_for("login"))

    return render_template("login.html")


@app.route("/verify_before_vote")
@login_required
def verify_before_vote():
    return render_template("verify_before_vote.html")


@app.route("/vote", methods=["GET", "POST"])
@login_required
def vote():
    # Enforce voting timings (5 AM to 7 PM)
    current_hour = datetime.now().hour
    if current_hour < 5 or current_hour >= 19:
        flash("Voting is only allowed between 5 AM and 7 PM.")
        return redirect(url_for("home"))
        
    # Check if user is verified first
    db = get_db()
    cursor = db.cursor()
    cursor.execute(
        "SELECT face_verified, voted FROM users WHERE id=?", (current_user.id,)
    )
    row = cursor.fetchone()

    if not row:
        db.close()
        return redirect(url_for("home"))

    is_verified, already_voted = row[0], row[1]

    if already_voted:
        db.close()
        flash("You have already voted!")
        return redirect(url_for("home"))

    # If not verified, redirect to verification
    if not is_verified:
        db.close()
        return redirect(url_for("verify_before_vote"))

    # User is verified and hasn't voted
    # Candidates with id, display name and symbol
    candidates = get_candidates()

    if request.method == "POST":
        selected = request.form.get("candidate")
        location = request.form.get("location", "Unknown Location")
        if selected:
            # store the candidate id (A/B/C) in votes table
            cursor.execute("INSERT INTO votes VALUES (?)", (selected,))
            vote_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            cursor.execute("UPDATE users SET voted=1, voted_time=?, voted_location=? WHERE id=?", (vote_time, location, current_user.id))
            db.commit()
            db.close()
            # Redirect to success page instead of flashing
            return redirect(url_for("vote_success"))
        else:
            flash("No candidate selected!")

    db.close()
    print(
        f"[DEBUG] Rendering vote page with {len(candidates)} candidates for {current_user.id}"
    )
    return render_template("vote.html", candidates=candidates)


# ---------- JSON API ----------
@app.route("/api/candidates", methods=["GET"])
def api_candidates():
    return {"ok": True, "candidates": get_candidates()}


@app.route("/api/vote", methods=["POST"])
@login_required
def api_vote():
    # Enforce voting timings (5 AM to 7 PM)
    current_hour = datetime.now().hour
    if current_hour < 5 or current_hour >= 19:
        return {"ok": False, "error": "Voting is only allowed between 5 AM and 7 PM."}, 403

    data = request.get_json() or {}
    candidate = data.get("candidate")
    location = data.get("location", "Unknown Location")
    if not candidate:
        return {"ok": False, "error": "Missing candidate"}, 400

    valid_ids = [c["id"] for c in get_candidates()]
    if candidate not in valid_ids:
        return {"ok": False, "error": "Invalid candidate"}, 400

    db = get_db()
    cursor = db.cursor()
    cursor.execute("SELECT voted FROM users WHERE id=?", (current_user.id,))
    row = cursor.fetchone()
    voted = row[0] if row else 0
    if voted:
        db.close()
        return {"ok": False, "error": "User already voted"}, 403

    try:
        cursor.execute("INSERT INTO votes VALUES (?)", (candidate,))
        vote_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        cursor.execute("UPDATE users SET voted=1, voted_time=?, voted_location=? WHERE id=?", (vote_time, location, current_user.id))
        db.commit()
        db.close()
        return {"ok": True, "message": "Vote recorded"}
    except Exception as e:
        db.rollback()
        db.close()
        return {"ok": False, "error": str(e)}, 500


@app.route("/api/verify_face", methods=["POST"])
@login_required
def api_verify_face():
    """Verify a captured face image (base64) against the stored face for current user.
    Simple ORB-feature matching used as a heuristic. Returns similarity score and match boolean.
    Also updates the face_verified flag in database on successful match.
    """
    data = request.get_json() or {}
    img_b64 = data.get("image")
    if not img_b64:
        return {"ok": False, "error": "No image provided"}, 400

    # Get stored face for user
    db = get_db()
    cursor = db.cursor()
    cursor.execute("SELECT face_image FROM users WHERE id=?", (current_user.id,))
    row = cursor.fetchone()

    if not row or not row[0]:
        db.close()
        return {"ok": False, "error": "No stored face on record"}, 404

    stored_b64 = row[0]

    try:

        def b64_to_cv2(b64str):
            header, _, data = b64str.partition(",")
            img_bytes = base64.b64decode(data if data else header)
            arr = np.frombuffer(img_bytes, np.uint8)
            img = cv2.imdecode(arr, cv2.IMREAD_COLOR)
            return img

        img_probe = b64_to_cv2(img_b64)
        img_stored = b64_to_cv2(stored_b64)

        if img_probe is None or img_stored is None:
            db.close()
            return {"ok": False, "error": "Failed to decode images"}, 400

        # Convert to grayscale
        g1 = cv2.cvtColor(img_probe, cv2.COLOR_BGR2GRAY)
        g2 = cv2.cvtColor(img_stored, cv2.COLOR_BGR2GRAY)

        # Detect faces with Haar cascade and crop to face region if possible
        try:
            cascade_path = cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
            face_cascade = cv2.CascadeClassifier(cascade_path)
            f1 = face_cascade.detectMultiScale(g1, scaleFactor=1.1, minNeighbors=4)
            f2 = face_cascade.detectMultiScale(g2, scaleFactor=1.1, minNeighbors=4)
            if len(f1) > 0:
                x, y, w, h = f1[0]
                g1 = g1[y : y + h, x : x + w]
            if len(f2) > 0:
                x, y, w, h = f2[0]
                g2 = g2[y : y + h, x : x + w]
        except Exception:
            pass

        # Resize to same size
        try:
            g2r = cv2.resize(g2, (200, 200))
            g1r = cv2.resize(g1, (200, 200))
        except Exception:
            db.close()
            return {"ok": False, "error": "Face normalization failed"}, 500

        # ORB feature matching
        orb = cv2.ORB_create()
        kp1, des1 = orb.detectAndCompute(g1r, None)
        kp2, des2 = orb.detectAndCompute(g2r, None)

        match_score = 0.0
        matched = False
        if des1 is not None and des2 is not None and len(des1) > 0 and len(des2) > 0:
            bf = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True)
            matches = bf.match(des1, des2)
            # good matches are those with small distance
            good = [m for m in matches if m.distance < 60]
            max_kp = max(1, max(len(kp1 or []), len(kp2 or [])))
            match_score = len(good) / float(max_kp)
            matched = match_score >= 0.40  # Meaningful threshold for ORB
        else:
            # fallback: histogram comparison
            h1 = cv2.equalizeHist(g1r)
            h2 = cv2.equalizeHist(g2r)
            hist1 = cv2.calcHist([h1], [0], None, [256], [0, 256])
            hist2 = cv2.calcHist([h2], [0], None, [256], [0, 256])
            cv2.normalize(hist1, hist1)
            cv2.normalize(hist2, hist2)
            score = cv2.compareHist(hist1, hist2, cv2.HISTCMP_CORREL)
            # convert correlation (-1..1) to 0..1
            match_score = (score + 1.0) / 2.0
            matched = match_score >= 0.85  # Much stricter histogram limit

        # If match is good, mark user as verified
        if matched:
            try:
                cursor.execute(
                    "UPDATE users SET face_verified=1 WHERE id=?", (current_user.id,)
                )
                db.commit()
            except Exception:
                pass

        db.close()
        return {"ok": True, "score": float(match_score), "matched": bool(matched)}
    except Exception as e:
        db.close()
        return {"ok": False, "error": str(e)}, 500


@app.route("/api/save_face", methods=["POST"])
@login_required
def api_save_face():
    """Save face image for first-time registration verification"""
    data = request.get_json() or {}
    img_b64 = data.get("image")
    if not img_b64:
        return {"ok": False, "error": "No image provided"}, 400

    db = get_db()
    cursor = db.cursor()
    try:
        # Save the face image and mark as verified
        cursor.execute(
            "UPDATE users SET face_image=?, face_verified=1 WHERE id=?",
            (img_b64, current_user.id),
        )
        db.commit()
        db.close()
        return {"ok": True, "message": "Face saved and verified"}
    except Exception as e:
        db.rollback()
        db.close()
        return {"ok": False, "error": str(e)}, 500


@app.route("/vote-success")
@login_required
def vote_success():
    """Show voting success message"""
    return render_template("vote_success.html")


@app.route("/results")
@login_required
def results():
    """Voter-facing results page"""
    db = get_db()
    cursor = db.cursor()
    cursor.execute("SELECT candidate, COUNT(*) FROM votes GROUP BY candidate")
    data = cursor.fetchall()
    db.close()

    votes = {row[0]: row[1] for row in data}
    candidates = get_candidates()
    return render_template("results.html", votes=votes, candidates=candidates)


def send_pending_vote_email(email):
    """Send Pending Vote Reminder via Email"""
    sender_email = "kaushikmg2000@gmail.com"
    sender_password = "sgcb vmow pdsy pwla"

    subject = "Vote Pending - VoteSure+"
    body = "Hello,\n\nYour vote is pending. Please login and cast your vote.\n\nRegards,\nVoteSure+ Team"

    msg = MIMEText(body)
    msg["Subject"] = subject
    msg["From"] = f"VoteSure+ <{sender_email}>"
    msg["To"] = email

    try:
        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
            server.login(sender_email, sender_password)
            server.sendmail(sender_email, email, msg.as_string())
        print(f"\n[EMAIL SUCCESS] Pending vote reminder sent to {email}\n")
    except Exception as e:
        print(f"\n[EMAIL FAILED] Could not send reminder to {email}. Error: {e}\n")


@app.route("/logout")
@login_required
def logout():
    # If a voter logs out and hasn't voted, send them an email
    if current_user.role == 'voter':
        db = get_db()
        cursor = db.cursor()
        cursor.execute("SELECT voted, email FROM users WHERE id=?", (current_user.id,))
        row = cursor.fetchone()
        db.close()
        if row and row[0] == 0:
            send_pending_vote_email(row[1])

    logout_user()
    return redirect(url_for("home"))


# Debug endpoint to list all routes
@app.route("/debug/routes")
def debug_routes():
    """List all registered routes"""
    routes = []
    for rule in app.url_map.iter_rules():
        routes.append(
            {"rule": str(rule), "methods": list(rule.methods - {"HEAD", "OPTIONS"})}
        )
    return {"routes": routes}


# ---------- EMAIL OTP AUTHENTICATION ----------


@app.route("/firebase_login")
def firebase_login_page():
    """Render the Email OTP Login page"""
    return render_template("firebase_login.html")


@app.route("/request-otp", methods=["POST"])
def request_otp():
    """Generate and send OTP for login"""
    data = request.get_json() or {}
    email = data.get("email").strip().lower()

    if not email:
        return {"ok": False, "error": "Email is required"}, 400

    # Check if user exists
    db = get_db()
    cursor = db.cursor()
    cursor.execute("SELECT id, role, name, phone FROM users WHERE id=?", (email,))
    user = cursor.fetchone()
    db.close()

    if not user:
        # For security, you might normally want to hide this, but for UX in this app:
        return {
            "ok": False,
            "error": "Email not registered. Please register first.",
        }, 404

    # Generate OTP
    otp = generate_otp()

    # Store in global otp_store (reuse existing store or create new key structure)
    # Storing with a timestamp would be better, but keeping it simple as per existing code style
    otp_store[email] = {
        "otp": otp,
        "expires": datetime.now() + timedelta(minutes=10),
        "type": "login",
    }

    # Send Email
    success, sent_otp = send_otp_email(email, otp)
    if success:
        return {"ok": True, "message": "OTP sent successfully"}
    else:
        # DEMO MODE: Email failed (likely bad credentials), provide the OTP in response
        return {
            "ok": True,
            "message": "⚠️ Demo Mode: Email sending failed. Use the code below.",
            "otp_demo": sent_otp,
        }


@app.route("/verify-otp-simple", methods=["POST"])
def verify_otp_simple():
    """Verify OTP and log user in"""
    data = request.get_json() or {}
    email = data.get("email").strip().lower()
    otp = data.get("otp")

    if not email or not otp:
        return {"ok": False, "error": "Email and OTP are required"}, 400

    if email not in otp_store:
        return {"ok": False, "error": "No OTP request found for this email"}, 400

    stored_data = otp_store[email]

    # Check if it matches
    if str(stored_data.get("otp")) == str(otp):
        # Check expiration if we added it
        if "expires" in stored_data and datetime.now() > stored_data["expires"]:
            del otp_store[email]
            return {"ok": False, "error": "OTP expired"}, 400

        # Login User
        db = get_db()
        cursor = db.cursor()
        cursor.execute("SELECT id, role FROM users WHERE id=?", (email,))
        user_row = cursor.fetchone()
        db.close()

        if user_row:
            user = User(user_row[0], user_row[1])
            login_user(user)
            # Cleanup OTP
            del otp_store[email]
            if user_row[1] == "admin":
                return {"ok": True, "redirect": url_for("home")}
            return {"ok": True, "redirect": url_for("capture_login_face")}
        else:
            return {"ok": False, "error": "User not found in database"}, 404
    else:
        return {"ok": False, "error": "Invalid OTP"}, 400


# Test endpoint to view all OTPs (for development only)
@app.route("/test-otps")
def test_otps():
    """Development endpoint to view all generated OTPs"""
    otps_list = []
    for email, data in otp_store.items():
        otps_list.append(
            {
                "email": email,
                "otp": data.get("otp"),
                "phone": data.get("phone"),
                "name": data.get("name"),
                "type": data.get("type", "registration"),
            }
        )
    for phone, otp in mock_otps.items():
        otps_list.append({"phone": phone, "otp": otp, "type": "login_otp"})
    return {
        "registration_otps": otp_store,
        "login_otps": mock_otps,
        "summary": otps_list,
    }


if __name__ == "__main__":
    app.run(debug=False)
