from flask import Flask, render_template, request, redirect, session, url_for
from flask_sqlalchemy import SQLAlchemy
from functools import wraps
from werkzeug.security import generate_password_hash, check_password_hash
from models import db, User, Medication, MedicationSchedule, Dose

app = Flask(__name__)
app.config['SECRET_KEY'] = 'wasd'

#--------------- DATABASE ---------------

DB_USERNAME = "easypilladmin"
DB_PASSWORD = "Group5123"
DB_SERVER = "easypill-db.mysql.database.azure.com"
DB_NAME = "easypill-db"

app.config["SQLALCHEMY_DATABASE_URI"] = f"mysql+pymysql://{DB_USERNAME}:{DB_PASSWORD}@{DB_SERVER}/{DB_NAME}"
db.init_app(app)

def add_medication(name):
    medication = Medication.query.filter_by(name=name).first()
    if not medication:
        medication = Medication(name=name)
        db.session.add(medication)
        db.session.commit() 
    
    return medication

def add_schedule(user_id, medication_id, repeat_type, x_interval, specific_days):
    schedule = MedicationSchedule(
        user_id=user_id,
        medication_id=medication_id,
        repeat_type=repeat_type,
        x_interval=x_interval,
        specific_days=specific_days
    )
    db.session.add(schedule)
    db.session.commit()

    return schedule

def add_dose(schedule_id, time, amount):
    dose = Dose(
        schedule_id=schedule_id, 
        time=time, 
        amount=amount
    )
    db.session.add(dose)
    db.session.commit()

# Cascades should delete doses as well
def delete_schedule(schedule_id):
    schedule = MedicationSchedule.query.get_or_404(schedule_id)
    db.session.delete(schedule)
    db.session.commit()

#--------------- FUNCTIONALITY ---------------

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('index')) # Intercept and redirect if not logged in
        return f(*args, **kwargs)
    return decorated_function

#--------------- ROUTING ---------------

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':

        # Retrieves form information
        email = request.form['email']
        password = request.form['password']
        confirm_password = request.form['confirm_password']

        # Check if email exists
        existing_user = User.query.filter_by(email = email).first()
        if existing_user:
            return render_template('register.html', error = "Email already registered.")
        
        # Check if passwords match
        if password != confirm_password:
            return render_template('register.html', error = "Passwords must match.")
        
        # Create new user
        hashed_password = generate_password_hash(password)
        new_user = User(email = email, password_hash = hashed_password)
        db.session.add(new_user)
        db.session.commit()
        return redirect(url_for('login'))
        
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':

        # Retrieves form information
        email = request.form['email']
        password = request.form['password']

        user = User.query.filter_by(email = email).first()
        if user and check_password_hash(user.password_hash, password):
            session['user_id'] = user.id
            return redirect(url_for('overview'))
        
        return render_template('login.html', error = "Invalid Credentials")
    
    return render_template('login.html')
    
@app.route('/overview')
@login_required
def overview():
    user_id = session.get('user_id')
    schedules = MedicationSchedule.query.filter_by(user_id=user_id).all()
    schedules2=schedules[:2]
    return render_template('overview.html', schedules=schedules2)

@app.route('/schedule')
@login_required
def schedule():
    return render_template('schedule.html')

@app.route('/alerts')
@login_required
def alerts():
        # Example list (replace with DB query later)
    alerts = [
        {'severity': 'high', 'message': 'Patient straight up dead smh :(', 'timestamp': '2025-04-01 16:00'},
        {'severity': 'medium', 'message': 'Patients got lit no drip', 'timestamp': '2025-04-01 12:30'},
        {'severity': 'low', 'message': 'Patient snorted the paracetamol - flippin legend', 'timestamp': '2025-04-01 08:00'}
    ]
    return render_template('alerts.html', alerts=alerts)


@app.route('/medication')
@login_required
def medication():
    user_id = session.get('user_id')
    schedules = MedicationSchedule.query.filter_by(user_id=user_id).all()
    return render_template('medication.html', schedules=schedules)

@app.route('/medication/add', methods=['GET', 'POST'])
@login_required
def medication_add():
    if request.method == 'POST':

        # Retrieves form information
        name = request.form.get('medication_name')
        frequency = request.form.get('frequency')
        specific_days = request.form.getlist('days')
        x_days_interval = request.form.get('x_days_interval') or None
        doses_per_day = int(request.form.get('doses_per_day'))

        doses = []
        for i in range(doses_per_day):
            time = request.form.get(f'time_{i}')
            dose = request.form.get(f'dose_{i}')
            if time and dose:
                doses.append({
                    'time': time,
                    'dose': int(dose)
                })

        # Checks for empty days selected
        if frequency == 'specific_days' and not specific_days:
            return render_template('medication-form.html', error="Please select at least one specific day.")
        
        # Checks for duplicate times (adds each dose to set and checks lengths)
        dose_times = [d['time'] for d in doses]
        if len(dose_times) != len(set(dose_times)):
            return render_template('medication-form.html', error="Each dose must have a unique time.")
        
        # Check if medication exists else adds it
        medication = add_medication(name)

        # Create a new schedule for the medication
        x_interval=int(x_days_interval) if frequency == 'x_days' else None
        specific_days= ",".join(specific_days) if frequency == 'specific_days' else None
        schedule = add_schedule(session['user_id'], medication.id,frequency, x_interval, specific_days)

        # Create each dose for new schedule
        for d in doses:
            add_dose(schedule.id, d['time'], d['dose'])
        
        return redirect(url_for('medication'))

    return render_template('medication-form.html')

@app.route('/settings')
@login_required
def settings():
    return render_template('overview.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(debug=True)