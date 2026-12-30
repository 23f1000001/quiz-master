from flask import Flask
from application.database import db
from db_init import initialize_database  # Import from db_init.py
from flask_login import LoginManager

app = None
login_manager = LoginManager()

def create_app():
    app = Flask(__name__)
    app.debug = True
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///quiz_database.sqlite3"
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['SECRET_KEY'] = "seckey"
    db.init_app(app)
    app.app_context().push()
    login_manager.init_app(app)
    return app

app = create_app()

with app.app_context():
    initialize_database()

from application.controllers import * 

if __name__ == '__main__':
    app.run(debug=True)