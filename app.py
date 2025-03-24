from flask import Flask, render_template, request, redirect, session, url_for
from flask_sqlalchemy import SQLAlchemy
from models import db, User

app = Flask(__name__)
app.config['SECRET_KEY'] = 'wasd'

#--------------- DATABASE ---------------

DB_USERNAME = "easypilladmin"
DB_PASSWORD = "Group5123"
DB_SERVER = "easypill-db.mysql.database.azure.com"
DB_NAME = "easypill-db"

app.config["SQLALCHEMY_DATABASE_URI"] = f"mysql+pymysql://{DB_USERNAME}:{DB_PASSWORD}@{DB_SERVER}/{DB_NAME}"
db.init_app(app)

#--------------- ROUTING ---------------

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']

        new_user = User(email = email, password_hash = password)
        db.session.add(new_user)
        db.session.commit()

        return redirect(url_for('login'))

    else:
        return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']

        return redirect(url_for('overview'))

    else:
        return render_template('login.html')
    
@app.route('/overview')
def overview():
    return render_template('overview.html')

@app.route('/schedule')
def schedule():
    return render_template('overview.html')

@app.route('/alerts')
def alerts():
    return render_template('overview.html')

@app.route('/settings')
def settings():
    return render_template('overview.html')

@app.route('/logout')
def logout():
    return render_template('overview.html')
    

if __name__ == '__main__':
    app.run(debug=True)