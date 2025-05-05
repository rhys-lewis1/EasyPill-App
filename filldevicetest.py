from app import app, db
from models import Device  # Adjust this import according to your project structure

with app.app_context():
    db.session.query(Device).update({"filled": 0})
    db.session.query(Device).update({"time_filled": None})
    db.session.commit() 