from flask import Flask, render_template, request, redirect, session, url_for, flash
import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = "orange_vk"

# Database connection function
def get_db_connection():
    conn = sqlite3.connect("users.db")
    conn.row_factory = sqlite3.Row  # Allows dictionary-like access to rows
    return conn



@app.route('/')
def home():
    return render_template('index.html')

@app.route('/caregiver_login_register')
def caregiver_login_register():
    return render_template('caregiver_login_register.html')

@app.route('/patient_login_register')
def patient_login_register():
    return render_template('patient_login_register.html')



#-----------caregiver login and register-----------

@app.route('/caregiver_register', methods=['GET', 'POST'])
def caregiver_register():
    if request.method == 'POST':
        print("test")
        username = request.form['username']
        password = request.form['password']
        hashed_password = generate_password_hash(password)

        conn = get_db_connection()
        cursor = conn.cursor()

        try:
            cursor.execute("INSERT INTO caregivers (username, password) VALUES (?, ?)", (username, hashed_password))
            conn.commit()
            flash("Registration successful! Please log in.", "success")
        except sqlite3.IntegrityError:
            flash("Username already exists. Choose a different one.", "danger")
        
        conn.close()
        return redirect(url_for('caregiver_login'))

    return render_template('caregiver_register.html')

@app.route('/caregiver_login', methods=['GET', 'POST'])
def caregiver_login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM caregivers WHERE username = ?", (username,))
        user = cursor.fetchone()
        conn.close()

        if user and check_password_hash(user["password"], password):
            session['user'] = username
            flash("Login successful!", "success")
            return redirect(url_for('homepage'))  
        else:
            flash("Invalid username or password.", "danger")

    return render_template('caregiver_login.html')

# ================== 🏥 Patient Register & Login ==================

@app.route('/patient_register', methods=['GET', 'POST'])
def patient_register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        hashed_password = generate_password_hash(password)

        conn = get_db_connection()
        cursor = conn.cursor()

        try:
            cursor.execute("INSERT INTO patients (username, password) VALUES (?, ?)", (username, hashed_password))
            conn.commit()
            flash("Registration successful! Please log in.", "success")
        except sqlite3.IntegrityError:
            flash("Username already exists. Choose a different one.", "danger")
        
        conn.close()
        return redirect(url_for('patient_login'))

    return render_template('patient_register.html')

@app.route('/patient_login', methods=['GET', 'POST'])
def patient_login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM patients WHERE username = ?", (username,))
        user = cursor.fetchone()
        conn.close()

        if user and check_password_hash(user["password"], password):
            session['user'] = username
            flash("Login successful!", "success")
            return redirect(url_for('home'))  
        else:
            flash("Invalid username or password.", "danger")

    return render_template('patient_login.html')

# ================== 🔐 Logout Route ==================

@app.route('/logout')
def logout():
    session.pop('user', None)
    flash("You have been logged out.", "info")
    return redirect(url_for('home'))

# ================== Main pages ==================

@app.route('/homepage')
def homepage():
    return render_template('homepage.html')

@app.route('/schedule')
def schedule():
    return render_template('schedule.html')

@app.route('/alerts')
def alerts():
    return render_template('alerts.html')

@app.route('/settings')
def settings():
    return render_template('settings.html')

if __name__ == '__main__':
    app.run(debug=True)