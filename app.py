from flask import Flask
from models import db
from flask_login import LoginManager
import os

app = Flask(__name__)

# Configuration
app.config['SECRET_KEY'] = 'your-secret-key-here' # Used for session security
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///vatmate.db' # Using SQLite for MVP simplicity
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Initialize Plugins
db.init_app(app)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

# Ensure the database is created
from routes import *
if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)