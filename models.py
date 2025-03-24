from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

#--------------- MODEL OF EACH TABLE (AZURE) ---------------

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)  

    medication_schedule = db.relationship('MedicationSchedule', backref='user', lazy=True)
    device = db.relationship('Device', backref='user', uselist=False)

    def __repr__(self):
        return f"<User {self.id} ({self.email})>"


class Medication(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False)
    description = db.Column(db.Text, nullable=True)

    medication_schedule = db.relationship('MedicationSchedule', backref='medication', lazy=True)

    def __repr__(self):
        return f"<Medication {self.name}>"
    

class MedicationSchedule(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    medication_id = db.Column(db.Integer, db.ForeignKey('medication.id'), nullable=False)
    time_to_dispense = db.Column(db.Time, nullable=False)
    repeat_type = db.Column(db.Enum('once', 'daily', 'weekly', name="repeat_types"), nullable=False)

    alert = db.relationship('Alert', backref='medication_schedule', lazy=True)

    def __repr__(self):
        return f"<Schedule {self.medication.name} at {self.time_to_dispense}>"
    

class Device(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), unique=True, nullable=False)

    alert = db.relationship('Alert', backref='device', lazy=True)

    def __repr__(self):
        return f"<Device {self.id}>"
    
    
class Alert(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    device_id = db.Column(db.Integer, db.ForeignKey('device.id'), nullable=False)
    schedule_id = db.Column(db.Integer, db.ForeignKey('schedule.id'), nullable=True)  # Optional 
    severity = db.Column(db.Enum('high', 'medium', 'low', 'none', name="severities"), nullable=False)
    message = db.Column(db.Text, nullable=False)
    time = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    status = db.Column(db.Enum('unread', 'read', name="alert_status"), default='unread', nullable=False)

    def __repr__(self):
        return f"<Alert {self.severity} - {self.message} - {self.time}>"