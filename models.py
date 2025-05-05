from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

#--------------- MODEL OF EACH TABLE (AZURE) ---------------

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)  

    medicationschedule = db.relationship('MedicationSchedule', backref='user', lazy=True)
    device = db.relationship('Device', backref='user', uselist=False)

    def __repr__(self):
        return f"<User {self.id} ({self.email})>"


class Medication(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False)
    description = db.Column(db.Text, nullable=True)

    medicationschedule = db.relationship('MedicationSchedule', backref='medication', lazy=True)

    def __repr__(self):
        return f"<Medication: {self.name} \n {self.description}>"
    
class MedicationDispense(db.Model):
    __tablename__ = 'medicationdispense'

    id = db.Column(db.Integer, primary_key=True)
    device_id = db.Column(db.Integer, db.ForeignKey('device.id'), nullable=False)
    event_time = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    dispensed = db.Column(db.Boolean, nullable=False, default=0)
    notes = db.Column(db.String, nullable=True)
    servo_angle = db.Column(db.Integer, nullable=False)

    device = db.relationship('Device', backref='medicationdispense', lazy=True)

    def __repr__(self):
        return f"<MedicationDispense device_id={self.device_id}, event_time={self.event_time}, dispensed={self.dispensed}, servo_angle={self.servo_angle}>"


class MedicationSchedule(db.Model):
    __tablename__ = 'medicationschedule'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    medication_id = db.Column(db.Integer, db.ForeignKey('medication.id'), nullable=False)
    repeat_type = db.Column(db.Enum('daily', 'specific_days', 'x_days', name="repeat_types"), nullable=False)
    x_interval = db.Column(db.Integer, nullable=True)
    x_interval_datetime = db.Column(db.DateTime, nullable=True, default=datetime.utcnow)
    specific_days = db.Column(db.String(50), nullable=True)

    doses = db.relationship('Dose', backref='medicationschedule', lazy=True)

    def __repr__(self):
        return f"<Schedule {self.medication.name} at {self.repeat_type}>"
    
class Dose(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    schedule_id = db.Column(db.Integer, db.ForeignKey('medicationschedule.id'), nullable=False)
    time = db.Column(db.Time, nullable=False)
    amount = db.Column(db.Integer, nullable=False)

    alerts = db.relationship('Alert', backref='dose', lazy=True)

    def __repr__(self):
        return f"<Schedule {self.medication.name} at {self.time}>"


class Device(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), unique=True, nullable=True)
    status = db.Column(db.Enum('on', 'off', name="device_status"), default='off', nullable=False)
    temperature = db.Column(db.Float, nullable=False)
    humidity = db.Column(db.Float, nullable=False)
    locked = db.Column(db.Boolean, nullable=False, default=False)
    filled = db.Column(db.Boolean, nullable=False, default=False)
    time_filled = db.Column(db.Time, nullable=False)


    alert = db.relationship('Alert', backref='device', lazy=True)

    def __repr__(self):
        return f"<Device {self.id}>"
    
    
class Alert(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    device_id = db.Column(db.Integer, db.ForeignKey('device.id'), nullable=False)
    dose_id = db.Column(db.Integer, db.ForeignKey('dose.id'), nullable=True)  # Optional 
    severity = db.Column(db.Enum('high', 'medium', 'low', 'none', name="severities"), nullable=False)
    message = db.Column(db.Text, nullable=False)
    time = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    status = db.Column(db.Enum('unread', 'read', name="alert_status"), default='unread', nullable=False)

    def __repr__(self):
        return f"<Alert {self.severity} - {self.message} - {self.time}>"