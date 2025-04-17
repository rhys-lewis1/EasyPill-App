from app import db, app
from models import Alert  # Import the Alert model

# Manually push the app context
with app.app_context():
    # Delete all alerts
    db.session.query(Alert).delete()
    db.session.commit()
    print("All alerts have been deleted.")



