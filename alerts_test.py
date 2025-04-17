from app import app, db
from models import Alert  # Adjust this import according to your project structure

# Function to add test alerts
def add_test_alerts():
    with app.app_context():
        test_alerts = [
            {'severity': 'high', 'message': 'Critical issue detected!', 'status': 'unread'},
            {'severity': 'medium', 'message': 'Warning: CPU usage high.', 'status': 'unread'},
            {'severity': 'low', 'message': 'Reminder: Low disk space.', 'status': 'unread'},
            {'severity': 'high', 'message': 'Security breach detected!', 'status': 'unread'},
            {'severity': 'medium', 'message': 'Update available for the system.', 'status': 'unread'}
        ]

        for alert in test_alerts:
            new_alert = Alert(device_id='1',
                              dose_id='1',
                              severity=alert['severity'], 
                              message=alert['message'], 
                              status=alert['status'], 
                              time=db.func.now())  # Use the current timestamp
            db.session.add(new_alert)
        
        db.session.commit()
        print("Test alerts have been added successfully!")

if __name__ == '__main__':
    add_test_alerts()
