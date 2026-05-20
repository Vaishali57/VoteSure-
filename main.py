from flask import Flask, render_template, request, redirect, url_for, flash, session
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
import random
import smtplib
from email.mime.text import MIMEText

app = Flask(__name__)
app.secret_key = 'your_secret_key'  # Change this to a random secret key

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

# Simple user store (in production, use a database)
users = {
    'admin': {'password': 'admin123', 'role': 'admin'},
    'user': {'password': 'user123', 'role': 'user'}
}

# Voting data
candidates = ['Vaishali', 'Shreenidhi']
votes = {candidate: 0 for candidate in candidates}
voted_users = set()

otp_sessions = {}

def send_otp_email(receiver_email, otp):
    sender_email = "your_email@gmail.com"  # Replace with your email
    sender_password = "your_app_password"  # Replace with app password
    subject = "Your OTP for VoteSure+ Login"
    body = f"Your OTP for logging into VoteSure+ is: {otp}. It is valid for this session."
    
    msg = MIMEText(body)
    msg['Subject'] = subject
    msg['From'] = sender_email
    msg['To'] = receiver_email
    
    try:
        server = smtplib.SMTP('smtp.gmail.com', 587)
        server.starttls()
        server.login(sender_email, sender_password)
        server.sendmail(sender_email, receiver_email, msg.as_string())
        server.quit()
        return True
    except Exception as e:
        print(f"Email send failed: {e}")
        return False

class User(UserMixin):
    def __init__(self, username, role):
        self.id = username
        self.role = role

@login_manager.user_loader
def load_user(user_id):
    if user_id in users:
        return User(user_id, users[user_id]['role'])
    return None

@app.route("/")
def home():
    return render_template("home.html")

@app.route("/verify_otp", methods=['GET', 'POST'])
def verify_otp():
    token = request.args.get('token')
    print(f"Received token: {token}")
    if not token or token not in otp_sessions:
        print(f"Token invalid or not in sessions: {token}")
        flash('Invalid or expired token. Please generate OTP again.')
        return redirect(url_for('login'))
    data = otp_sessions[token]
    print(f"Data for token: {data}")
    if request.method == 'POST':
        otp = request.form['otp']
        print(f"Entered OTP: {otp}, expected: {data['otp']}")
        if otp == data['otp']:
            email = data['email']
            for username, user_data in users.items():
                if user_data['email'] == email:
                    user = User(username, user_data['role'])
                    login_user(user)
                    del otp_sessions[token]
                    return redirect(url_for('home'))
        flash('Invalid OTP')
    return render_template("verify_otp.html")

@app.route("/about")
def about():
    return render_template("about.html")

@app.route("/login", methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        if request.form.get('action') == 'generate_otp':
            email = request.form['email']
            for username, data in users.items():
                if data['email'] == email:
                    otp = str(random.randint(100000, 999999))
                    data['otp'] = otp
                    token = str(random.randint(1000000000, 9999999999))  # random token
                    otp_sessions[token] = {'email': email, 'otp': otp}
                    print(f"Generated token: {token} for {email}")
                    flash(f'OTP sent to {email}.')
                    return redirect(url_for('verify_otp', token=token))
            else:
                flash('Email not registered')
    return render_template("login.html")

@app.route("/register", methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        email = request.form['email']
        aadhaar_id = request.form['aadhaar_id']
        
        # Check if username already exists
        if username in users:
            flash('Username already exists')
            return redirect(url_for('register'))
        
        # Check if email already exists
        for user_data in users.values():
            if user_data.get('email') == email:
                flash('Email already registered')
                return redirect(url_for('register'))
        
        # Check if Aadhaar ID already exists
        for user_data in users.values():
            if user_data.get('aadhaar_id') == aadhaar_id:
                flash('Aadhaar ID already registered')
                return redirect(url_for('register'))
        
        # Register the user
        otp = str(random.randint(100000, 999999))
        users[username] = {'password': password, 'role': 'user', 'email': email, 'aadhaar_id': aadhaar_id, 'otp': otp}
        
        flash('Registration successful. OTP sent to your email.')
        return render_template("register.html")
    
    return render_template("register.html")

@app.route("/vote", methods=['GET', 'POST'])
@login_required
def vote():
    if current_user.id in voted_users:
        flash('You have already voted')
        return redirect(url_for('home'))
    if request.method == 'POST':
        candidate = request.form['candidate']
        if candidate in votes:
            votes[candidate] += 1
            voted_users.add(current_user.id)
            flash('Vote cast successfully')
            return redirect(url_for('home'))
        flash('Invalid candidate')
    return render_template("vote.html", candidates=candidates)

@app.route("/results")
@login_required
def results():
    if current_user.role != 'admin':
        flash('Access denied')
        return redirect(url_for('home'))
    return render_template("results.html", votes=votes)

@app.route("/logout")
@login_required
def logout():
    logout_user()
    return redirect(url_for('home'))

if __name__ == "__main__":
    app.run(debug=True)