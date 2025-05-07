from flask import jsonify, Flask, flash, render_template, request, redirect, session, url_for
from flask_sqlalchemy import SQLAlchemy
from datetime import date, timedelta, datetime
from functools import wraps
from sqlalchemy import case, or_
from werkzeug.security import generate_password_hash, check_password_hash
from models import db, User, Medication, MedicationDispense, MedicationSchedule, Dose, Alert, Device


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

#Cascades should delete doses as well
def delete_schedule(schedule_id):
    MedicationSchedule.query.filter_by(id=schedule_id).delete()
    db.session.commit()

#used to verify whether or not a user has linked their acount with a device
def user_has_device(user_id: int) -> bool:
    return db.session.query(Device).filter(Device.user_id == user_id).first() is not None


def push_alert_if_needed(device_id, severity, message, dose_id=None):
    one_hour_ago = datetime.now() - timedelta(hours=1)

    # Check for unread alert OR recent alert with same message and device_id
    existing_alert = Alert.query.filter(
        Alert.device_id == device_id,
        Alert.message == message,
        or_(
            Alert.status == 'unread',
            Alert.time >= one_hour_ago
        )
    ).first()

    if not existing_alert:
        new_alert = Alert(
            device_id=device_id,
            severity=severity,
            message=message,
            time=datetime.now(),
            status='unread',
            dose_id=dose_id
        )
        db.session.add(new_alert)
        db.session.commit()

#--------------- FUNCTIONALITY ---------------

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('index')) # Intercept and redirect if not logged in
        return f(*args, **kwargs)
    return decorated_function

def getTodaysSchedule(user_id):
    schedules = MedicationSchedule.query.filter_by(user_id=user_id).all()
    
    today = date.today()
    weekday = today.weekday() 
    today_schedule = []

    for schedule in schedules:
        for dose in schedule.doses:
            # Daily: every day
            if schedule.repeat_type == "daily":
                today_schedule.append(dose)

            # Specific days
            elif schedule.repeat_type == "specific_days":
                if schedule.specific_days:
                    selected_days = schedule.specific_days.split(",")
                    day_map = {'mon': 0, 'tue': 1, 'wed': 2, 'thu': 3, 'fri': 4, 'sat': 5, 'sun': 6}
                    for d in selected_days:
                        if day_map.get(d.strip().lower()) == weekday:
                            today_schedule.append(dose)
                            break

            # X Days from start date
            elif schedule.repeat_type == "x_days" and schedule.x_interval_datetime and schedule.x_interval:
                start_date = schedule.x_interval_datetime.date()
                delta = (today - start_date).days
                if delta >= 0 and delta % schedule.x_interval == 0:
                    today_schedule.append(dose)

    # Sort by dose time
    today_schedule.sort(key=lambda d: d.time)

    # Convert to format
    result = [{"h": d.time.hour, "m": d.time.minute} for d in today_schedule]
    return result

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

    device_present=user_has_device(user_id=user_id)
    device=Device.query.filter_by(user_id=user_id).all()
    if device_present == True:
        temperature=device[0].temperature
        humidity=device[0].humidity
        filled = device[0].filled
        print(device[0].__dict__)
        locked=device[0].locked
        if temperature > 30:
            push_alert_if_needed(device[0].id, "high", "Device temperature is too high!")
        elif temperature > 25:
            push_alert_if_needed(device[0].id, "medium", "Device temperature is above normal.")
        if humidity > 60:
            push_alert_if_needed(device[0].id, "high", "Device humidity is too high!")
        elif humidity > 50:
            push_alert_if_needed(device[0].id, "medium", "Device humidity is above normal.")
    else:
        temperature=None
        humidity=None
        locked=None
        filled=None
    
    upcoming_doses = []

    now = datetime.now()

    for schedule in schedules:
        for dose in schedule.doses:
            # Generate upcoming datetimes for this dose
            for i in range(7):  # look up to 7 days ahead
                check_date = now.date() + timedelta(days=i)
                dose_datetime = datetime.combine(check_date, dose.time)

                if dose_datetime >= now:
                    if schedule.repeat_type == "daily":
                        upcoming_doses.append((dose_datetime, schedule, dose))
                    elif schedule.repeat_type == "specific_days":
                        if schedule.specific_days:
                            selected_days = schedule.specific_days.split(",")
                            day_map = {'mon': 0, 'tue': 1, 'wed': 2, 'thu': 3, 'fri': 4, 'sat': 5, 'sun': 6}
                            if day_map.get(check_date.strftime('%a').lower()) in [
                                day_map[d.strip().lower()] for d in selected_days
                            ]:
                                upcoming_doses.append((dose_datetime, schedule, dose))
                    elif schedule.repeat_type == "x_days" and schedule.x_interval_datetime and schedule.x_interval:
                        start_date = schedule.x_interval_datetime.date()
                        delta = (check_date - start_date).days
                        if delta >= 0 and delta % schedule.x_interval == 0:
                            upcoming_doses.append((dose_datetime, schedule, dose))

    # Sort and slice
    upcoming_doses.sort(key=lambda x: x[0])
    next_three = upcoming_doses[:3]

            
    if device_present:# Get alerts using relationship query
        alerts = Alert.query.filter(Alert.device_id == device[0].id,Alert.status == 'unread').order_by(Alert.time.desc()).all()
    else:
        alerts = []

    device_present=user_has_device(user_id=user_id)
    return render_template(
        'overview.html',
        next_three=next_three,
        alerts=alerts,
        device_present=device_present,
        humidity=humidity,
        temperature=temperature,
        locked=locked,
        filled = filled
    )

@app.route('/toggle-lock', methods=['POST'])
@login_required
def toggle_lock():
    try:
        user_id = session.get('user_id')
        device = Device.query.filter_by(user_id=user_id).first()

        if not device:
            return jsonify({'status': 'error', 'message': 'Device not found'}), 404

        # Toggle the locked value
        data = request.get_json()
        device.locked = data.get('locked', not device.locked)
        db.session.commit()

        return jsonify({'status': 'success', 'locked': device.locked}), 200
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500

@app.route('/fill-device')
@login_required
def fill_device():
    user_id = session.get('user_id')
    schedules = MedicationSchedule.query.filter_by(user_id=user_id).all()
    today = date.today()
    weekday = today.weekday()  # 0=Monday
    device = Device.query.filter_by(user_id=user_id).first()

    
    today = date.today()

    # Check if device exists before accessing its properties
    if device:
        # Reset filled status if it's a new day or never been filled
        if device.time_filled is None or device.time_filled != today:
            device.filled = False
            db.session.commit()

    today_doses = []

    if schedules:
        for schedule in schedules:
            for dose in schedule.doses:
                # Repeat daily
                if schedule.repeat_type == "daily":
                    today_doses.append((schedule, dose))

                # Repeat on specific days
                elif schedule.repeat_type == "specific_days":
                    if schedule.specific_days:
                        selected_days = schedule.specific_days.split(",")
                        day_map = {'mon': 0, 'tue': 1, 'wed': 2, 'thu': 3, 'fri': 4, 'sat': 5, 'sun': 6}
                        for d in selected_days:
                            if day_map.get(d.strip().lower()) == weekday:
                                today_doses.append((schedule, dose))

                # Repeat every x days
                elif schedule.repeat_type == "x_days" and schedule.x_interval_datetime and schedule.x_interval:
                    start_date = schedule.x_interval_datetime.date()
                    delta = (today - start_date).days
                    if delta >= 0 and delta % schedule.x_interval == 0:
                        today_doses.append((schedule, dose))

        # Sort by dose time (for order of dispensation)
        today_doses.sort(key=lambda entry: entry[1].time)
        return render_template('fill_device.html', today_doses=today_doses, device = device, empty = False)
    
    return render_template('fill_device.html', empty = True)

@app.route('/confirm-fill', methods=['POST'])
@login_required
def confirm_fill():
    user_id = session.get('user_id')
    device = Device.query.filter_by(user_id=user_id).first()

    today = date.today()

    if device:
        device.filled = True
        device.time_filled = today
        db.session.commit()
        flash('Device marked as filled for today.')
    else:
        flash('No device found for your account.')

    return redirect(url_for('fill_device'))

@app.route('/schedule')
@app.route('/schedule/<int:week_num>')
@login_required
def schedule(week_num=0):
    user_id = session.get('user_id')
    schedules = MedicationSchedule.query.filter_by(user_id=user_id).all()

    # Get start of selected week (Monday)
    today = date.today()
    start_of_week = today - timedelta(days=today.weekday()) + timedelta(weeks=week_num)
    week_dates = [start_of_week + timedelta(days=i) for i in range(7)]

    days = [[] for _ in range(7)]

    for schedule in schedules:
        for dose in schedule.doses:

            for i, check_date in enumerate(week_dates):
                weekday = check_date.weekday()

                # Daily: every day
                if schedule.repeat_type == "daily":
                    days[weekday].append((schedule, dose))

                # Specific days
                elif schedule.repeat_type == "specific_days":
                    if schedule.specific_days:
                        selected_days = schedule.specific_days.split(",")
                        day_map = {'mon': 0, 'tue': 1, 'wed': 2, 'thu': 3, 'fri': 4, 'sat': 5, 'sun': 6}
                        for d in selected_days:
                            if day_map.get(d.strip().lower()) == weekday:
                                days[weekday].append((schedule, dose))

                # X Days from start date
                elif schedule.repeat_type == "x_days" and schedule.x_interval_datetime and schedule.x_interval:
                    start_date = schedule.x_interval_datetime.date()
                    delta = (check_date - start_date).days
                    if delta >= 0 and delta % schedule.x_interval == 0:
                        days[weekday].append((schedule, dose))
                        
    for day in days:
        day.sort(key=lambda entry: entry[1].time)

    return render_template(
        'schedule.html',
        days=days,
        week_num=week_num,
        week_dates=week_dates,
        current_date=date.today()
    )

@app.route('/alerts')
@login_required
def alerts():
    user = User.query.get(session['user_id'])
    device = user.device

    if not device:
        return render_template('alerts.html', unread_alerts=[], read_alerts=[])

    # Use relationship and list comprehension to separate by status
    unread_alerts = [alert for alert in device.alert if alert.status == 'unread']
    read_alerts = [alert for alert in device.alert if alert.status == 'read']

    return render_template('alerts.html', unread_alerts=unread_alerts, read_alerts=read_alerts, alerts=alerts)


@app.route('/mark_alert_read/<int:alert_id>', methods=['POST'])
def mark_alert_read(alert_id):
    alert = Alert.query.get_or_404(alert_id)
    alert.status = 'read'  # Or whatever your status enum string is
    db.session.commit()
    return redirect(url_for('alerts'))

@app.route('/mark_alert_read2/<int:alert_id>', methods=['POST'])
def mark_alert_read2(alert_id):
    alert = Alert.query.get_or_404(alert_id)
    alert.status = 'read'  # Or whatever your status enum string is
    db.session.commit()
    return redirect(url_for('overview'))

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

@app.route('/medication/<int:schedule_id>', methods=['GET', 'POST'])
@login_required
def medication_edit(schedule_id):

    # Check if it belongs to the current user via schedules
    user_id = session.get('user_id')
    schedule = MedicationSchedule.query.filter_by(id=schedule_id, user_id=user_id).first()
    if not schedule:
        return "Unauthorized"
    
    medication = Medication.query.get_or_404(schedule.medication_id)
    doses = Dose.query.filter_by(schedule_id=schedule_id).order_by(Dose.time).all()
    
    if request.method == 'POST':
        medication.name = request.form.get('medication_name')
        frequency = request.form.get('frequency')
        specific_days = request.form.getlist('days')
        x_days_interval = request.form.get('x_days_interval') or None
        doses_per_day = int(request.form.get('doses_per_day'))

        dose_times = []
        new_doses = []

        for i in range(doses_per_day):
            time = request.form.get(f'time_{i}')
            dose = request.form.get(f'dose_{i}')
            if time and dose:
                if time in dose_times:
                    return render_template('medication-form.html', error="Each dose must have a unique time.", medication=medication, schedule=schedule, doses=doses, editing=True)
                dose_times.append(time)
                new_doses.append({'time': time, 'dose': int(dose)})

        if frequency == 'specific_days' and not specific_days:
            return render_template('medication-form.html', error="Please select at least one day.", medication=medication, schedule=schedule, doses=doses, editing=True)

        # Update medication and schedule
        schedule.repeat_type = frequency
        schedule.x_interval = int(x_days_interval) if frequency == 'x_days' else None
        schedule.specific_days = ",".join(specific_days) if frequency == 'specific_days' else None

        # Clear and recreate doses
        Dose.query.filter_by(schedule_id=schedule.id).delete()
        for d in new_doses:
            add_dose(schedule.id, d['time'], d['dose'])

        db.session.commit()
        return redirect(url_for('medication'))
    
    return render_template('medication-form.html', medication=medication, schedule=schedule, doses=doses, editing=True)


@app.route('/medication/remove/<int:schedule_id>', methods=['GET', 'POST'])
@login_required
def medication_remove(schedule_id):

    # Check if it belongs to the current user via schedules
    user_id = session.get('user_id')
    user_schedule = MedicationSchedule.query.filter_by(id=schedule_id, user_id=user_id).first()
    if not user_schedule:
        return "Unauthorized"
    
    delete_schedule(schedule_id)

    return redirect(url_for('medication'))

@app.route('/settings', methods=['GET', 'POST'])
@login_required
def settings():
    user_id = session.get('user_id')
    user = User.query.get(user_id)
    new_device_id = request.form.get('device_id')

    if request.method == 'POST':
        if not new_device_id:
            return render_template('settings.html', error="Device ID is required.", device=user.device)

        # Check if the device exists
        device = Device.query.get(new_device_id)
        if not device:
            return render_template('settings.html', error="Device not found.", device=user.device)

        # If device is already linked to another user
        if device.user_id and device.user_id != user.id:
            return render_template('settings.html', error="This device is already linked to another user.", device=user.device)

        # Unlink current device BEFORE assigning new one
        if user.device.id and user.device.id != int(new_device_id):
            current_device = Device.query.get(user.device.id)
            if current_device:
                current_device.user_id = None
                db.session.commit()

        # Link user to the new device
        device.user_id = user.id
        user.device_id = device.id

        db.session.commit()
        return render_template('settings.html', message="Device linked successfully.", device=device)
    return render_template('settings.html')

@app.route('/todays-schedule', methods=['GET'])
def get_todays_schedule():
<<<<<<< Updated upstream
    user_id = session.get('user_id')
    return jsonify(getTodaysSchedule(user_id))
=======
    #user_id = session.get('user_id') or 6
    return jsonify(getTodaysSchedule())
>>>>>>> Stashed changes

def mark_dispensed(data):
    try:
        data = request.get_json()
        device_id = data.get('device_id')
        servo_angle = data.get('servo_angle')
        dispensed = data.get('dispensed')
        notes = data.get('notes')
        event_time = data.get('event_time')

        if not all([device_id, servo_angle is not None, dispensed is not None]):
            return jsonify({'status': 'error', 'message': 'Missing required parameters'}), 400

        medication_dispense = MedicationDispense(
            device_id=device_id,
            event_time=datetime.strptime(event_time, '%Y-%m-%d %H:%M:%S') if event_time else datetime.utcnow(),
            notes=notes,
            servo_angle=servo_angle
        )

        db.session.add(medication_dispense)
        db.session.flush()
        db.session.commit()

        return jsonify({'status': 'success', 'message': 'Medication dispense recorded successfully'}), 200
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500


def post_alert(data):
    try:
        data = request.get_json()

        device_id = data.get('device_id')
        severity = data.get('severity')
        message = data.get('message')
        status = data.get('status')
        time = data.get('time')
        dose_id = data.get('dose_id')

        # Check for required fields
        if not all([device_id, severity, message, status, time, dose_id]):
            return jsonify({'status': 'error', 'message': 'Missing required parameters'}), 400

        alert = Alert(
            device_id=device_id,
            severity=severity,
            message=message,
            status=status,
            time=db.func.now(),
            dose_id=dose_id
        )

        db.session.add(alert)
        
        db.session.commit()

        return jsonify({'status': 'success', 'message': 'Alert saved to database'}), 200

    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500

def update_device_status(data):
    try:
        data = request.get_json()
        user_id = data.get('user_id')
        status = data.get('status')
        temperature = data.get('temperature')
        humidity = data.get('humidity')
                
        if user_id is None or status is None or temperature is None or humidity is None:
            return jsonify({'status': 'error', 'message': 'Missing required parameters'}), 400

        # Check if a device already exists for this user
        device = Device.query.filter_by(user_id=user_id).first()

        if device:
            device.status = status
            device.temperature = temperature
            device.humidity = humidity
        else:
            device = Device(
                user_id=user_id,
                status=status,
                temperature=temperature,
                humidity=humidity
            )
            db.session.add(device)
        db.session.flush()
        db.session.commit()

        return jsonify({'status': 'success', 'message': 'Device table updated successfully'}), 200
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500

@app.route('/api/device-status', methods=['GET'])
def get_device_status():
    # e.g. call /api/device-status?device_id=1
    device_id = request.args.get('device_id', type=int)
    if device_id is None:
        return jsonify({'status':'error','message':'device_id required'}), 400

    device = Device.query.get_or_404(device_id)
    # return the “locked” column
    return jsonify({'locked': device.locked}), 200

@app.route('/api/device-data', methods=['POST'])
def handle_device_data():
    try:
        data = request.get_json()
        
        # Log incoming data
        print("Received payload:", data)

        # === Check if it's medication dispense data ===
        if 'servo_angle' in data and 'dispensed' in data:
            return mark_dispensed(data)

        # === Check if it's general device status data ===
        elif 'status' in data and 'temperature' in data and 'humidity' in data:
            return update_device_status(data)
        
        # === Check if it's alert data ===
        elif 'severity' in data:
            return post_alert(data)

        else:
            return jsonify({'status': 'error', 'message': 'Unknown data format'}), 400

    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('index'))

@app.route('/video')
@login_required
def video():
    return render_template('video.html')



if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5001)

